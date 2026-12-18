import * as vscode from 'vscode';
import * as fs from 'node:fs';
import * as path from 'node:path';
import * as http from 'node:http';
import * as net from 'node:net';
import { spawn, type ChildProcessWithoutNullStreams } from 'node:child_process';

function freeLocalPort(): Promise<number> {
  return new Promise((resolve, reject) => {
    const server = net.createServer();
    server.once('error', reject);
    server.listen(0, '127.0.0.1', () => {
      const address = server.address();
      if (!address || typeof address === 'string') {
        server.close();
        reject(new Error('Could not reserve a local TCP port.'));
        return;
      }
      server.close(() => resolve(address.port));
    });
  });
}

export class BackendManager implements vscode.Disposable {
  private process: ChildProcessWithoutNullStreams | undefined;
  private startPromise: Promise<void> | undefined;
  private port: number | undefined;
  private stopped = false;
  private lastError = '';

  constructor(
    private readonly context: vscode.ExtensionContext,
    private readonly output: vscode.OutputChannel
  ) {}

  private choosePython(): string {
    const configured = vscode.workspace.getConfiguration('syntaxSensei').get<string>('pythonPath')?.trim();
    if (configured) {
      return configured;
    }
    const paths = process.platform === 'win32'
      ? [path.join(this.context.extensionPath, '.venv', 'Scripts', 'python.exe')]
      : [path.join(this.context.extensionPath, '.venv', 'bin', 'python')];
    for (const candidate of paths) {
      if (fs.existsSync(candidate)) {
        return candidate;
      }
    }
    return process.platform === 'win32' ? 'python' : 'python3';
  }

  async ensureRunning(): Promise<void> {
    if (this.stopped) {
      throw new Error('The extension is shutting down.');
    }
    if (!this.startPromise) {
      this.startPromise = this.start().catch((error: unknown) => {
        this.startPromise = undefined;
        throw error;
      });
    }
    return this.startPromise;
  }

  private async start(): Promise<void> {
    await vscode.workspace.fs.createDirectory(this.context.globalStorageUri);
    const dbFile = path.join(this.context.globalStorageUri.fsPath, 'progress.sqlite3');
    const port = await freeLocalPort();
    const python = this.choosePython();
    this.lastError = '';
    this.port = port;
    this.output.appendLine(`[Syntax-Sensei] Starting local backend on 127.0.0.1:${port}`);
    this.output.appendLine(`[Syntax-Sensei] Python executable: ${python}`);
    const child = spawn(
      python,
      ['-m', 'uvicorn', 'backend.app.main:app', '--host', '127.0.0.1', '--port', String(port), '--no-access-log'],
      {
        cwd: this.context.extensionPath,
        windowsHide: true,
        env: { ...process.env, SYNTAX_SENSEI_DB_PATH: dbFile },
        shell: false
      }
    );
    this.process = child;
    child.stdout.on('data', data => this.output.append(String(data).trimEnd() + '\n'));
    child.stderr.on('data', data => this.output.append(String(data).trimEnd() + '\n'));
    child.on('error', err => {
      this.lastError = err.message;
      this.output.appendLine(`[Syntax-Sensei] Python process error: ${err.message}`);
    });
    child.on('exit', (code, signal) => {
      this.output.appendLine(`[Syntax-Sensei] Backend exited: code=${code}, signal=${signal}`);
      if (this.process === child) {
        this.process = undefined;
        this.port = undefined;
        this.startPromise = undefined;
      }
    });

    for (let attempt = 0; attempt < 50; attempt += 1) {
      if (this.lastError) {
        throw new Error(`Backend could not start: ${this.lastError}. See Output > Syntax-Sensei.`);
      }
      if (child.exitCode !== null) {
        throw new Error(`Python backend exited with code ${child.exitCode}. See Output > Syntax-Sensei.`);
      }
      try {
        const health = await this.requestRaw('/health', 'GET');
        if ((health as { status?: string }).status === 'ok') {
          this.output.appendLine('[Syntax-Sensei] Local backend ready.');
          return;
        }
      } catch {
        // Startup is still in progress.
      }
      await new Promise(resolve => setTimeout(resolve, 200));
    }
    child.kill();
    throw new Error('Local backend did not become ready. Verify backend dependencies and see Output > Syntax-Sensei.');
  }

  private async requestRaw(route: string, method: 'GET' | 'POST', body?: object, timeoutMs = 4000): Promise<unknown> {
    if (!this.port) {
      throw new Error('Backend has not started.');
    }
    const payload = body ? JSON.stringify(body) : undefined;
    const port = this.port;
    return new Promise((resolve, reject) => {
      const req = http.request({
        hostname: '127.0.0.1', port, path: route, method, timeout: timeoutMs,
        headers: payload ? { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(payload) } : {}
      }, response => {
        const chunks: Buffer[] = [];
        let length = 0;
        response.on('data', (chunk: Buffer) => {
          length += chunk.length;
          if (length > 1024 * 1024) {
            req.destroy(new Error('Backend response exceeded size limit.'));
            return;
          }
          chunks.push(chunk);
        });
        response.on('end', () => {
          try {
            const json = JSON.parse(Buffer.concat(chunks).toString('utf8')) as unknown;
            if ((response.statusCode ?? 500) >= 400) {
              reject(new Error(`Backend HTTP ${response.statusCode}: ${JSON.stringify(json)}`));
            } else {
              resolve(json);
            }
          } catch (error) {
            reject(error);
          }
        });
        response.on('error', reject);
      });
      req.on('error', reject);
      req.on('timeout', () => req.destroy(new Error('Local backend request timed out.')));
      if (payload) {
        req.write(payload);
      }
      req.end();
    });
  }

  async getBootstrap(): Promise<unknown> {
    await this.ensureRunning();
    return this.requestRaw('/api/bootstrap', 'GET');
  }

  async updateProgress(lessonId: string, completed: boolean): Promise<unknown> {
    await this.ensureRunning();
    if (!/^[a-z0-9-]{1,64}$/.test(lessonId)) {
      throw new Error('Invalid lesson ID.');
    }
    return this.requestRaw(`/api/lessons/${lessonId}/progress`, 'POST', { completed });
  }

  // Phase 3.1 catalog endpoints. Existing Python preview API is unchanged.
  async getLearningSummary(): Promise<unknown> {
    await this.ensureRunning();
    return this.requestRaw('/api/learning/summary', 'GET');
  }

  async recordLearningVisit(courseId: string, itemId: string, kind: string): Promise<unknown> {
    await this.ensureRunning();
    if (!/^[a-z]{1,20}$/.test(courseId) || !/^[a-z0-9-]{1,80}$/.test(itemId) ||
        !['chapter', 'lesson', 'course', 'assessment', 'legacy'].includes(kind)) {
      throw new Error('Invalid learning visit.');
    }
    return this.requestRaw('/api/learning/visits', 'POST', {
      course_id: courseId, item_id: itemId, kind
    });
  }

  async getCourses(): Promise<unknown> {
    await this.ensureRunning();
    return this.requestRaw('/api/courses', 'GET');
  }

  async getCourse(courseId: string): Promise<unknown> {
    await this.ensureRunning();
    if (!/^[a-z]{1,20}$/.test(courseId)) throw new Error('Invalid course ID.');
    return this.requestRaw(`/api/courses/${courseId}`, 'GET');
  }

  async getCourseLesson(lessonId: string): Promise<unknown> {
    await this.ensureRunning();
    if (!/^[a-z0-9-]{1,64}$/.test(lessonId)) throw new Error('Invalid course lesson ID.');
    return this.requestRaw(`/api/course-lessons/${lessonId}`, 'GET');
  }

  async setCourseLessonProgress(lessonId: string, completed: boolean): Promise<unknown> {
    await this.ensureRunning();
    if (!/^[a-z0-9-]{1,64}$/.test(lessonId)) throw new Error('Invalid course lesson ID.');
    return this.requestRaw(`/api/course-lessons/${lessonId}/progress`, 'POST', { completed });
  }

  async getReviewedConcept(courseId: string, term: string): Promise<unknown> {
    await this.ensureRunning();
    if (!/^[a-z]{1,20}$/.test(courseId) || !term.trim() || term.length > 80) {
      throw new Error('Invalid course concept request.');
    }
    return this.requestRaw(`/api/concept-lookup?course_id=${encodeURIComponent(courseId)}&term=${encodeURIComponent(term)}`, 'GET');
  }

  // Phase 3.2 Programming Logic Foundation; all content is reviewed and offline.
  async getLogicIndex(): Promise<unknown> {
    await this.ensureRunning();
    return this.requestRaw('/api/logic', 'GET');
  }

  async getLogicChapter(chapterId: string): Promise<unknown> {
    await this.ensureRunning();
    if (!/^logic-(0[1-9]|1[0-2])$/.test(chapterId)) throw new Error('Invalid logic chapter ID.');
    return this.requestRaw(`/api/logic/${chapterId}`, 'GET');
  }

  async setLogicProgress(chapterId: string, completed: boolean): Promise<unknown> {
    await this.ensureRunning();
    if (!/^logic-(0[1-9]|1[0-2])$/.test(chapterId)) throw new Error('Invalid logic chapter ID.');
    return this.requestRaw(`/api/logic/${chapterId}/progress`, 'POST', { completed });
  }

  async getLogicConcept(chapterId: string, term: string): Promise<unknown> {
    await this.ensureRunning();
    if (!/^logic-(0[1-9]|1[0-2])$/.test(chapterId) || !term.trim() || term.length > 80) {
      throw new Error('Invalid logic concept request.');
    }
    return this.requestRaw(`/api/logic-concept?chapter_id=${encodeURIComponent(chapterId)}&term=${encodeURIComponent(term)}`, 'GET');
  }

  // Phase 3.3 assessments: all grading stays in the trusted Python backend.
  async getAssessments(): Promise<unknown> {
    await this.ensureRunning();
    return this.requestRaw('/api/assessments', 'GET');
  }

  async getAssessmentOverview(): Promise<unknown> {
    await this.ensureRunning();
    return this.requestRaw('/api/assessments/overview', 'GET');
  }

  async getAssessmentHistory(): Promise<unknown> {
    await this.ensureRunning();
    return this.requestRaw('/api/assessments/history', 'GET');
  }

  async createAssessmentAttempt(assessmentId: string): Promise<unknown> {
    await this.ensureRunning();
    if (!/^[a-z0-9-]{1,65}$/.test(assessmentId)) throw new Error('Invalid assessment ID.');
    return this.requestRaw(`/api/assessments/${assessmentId}/attempts`, 'POST');
  }

  async getAssessmentAttempt(attemptId: string): Promise<unknown> {
    await this.ensureRunning();
    if (!/^[0-9a-f]{32}$/.test(attemptId)) throw new Error('Invalid attempt ID.');
    return this.requestRaw(`/api/attempts/${attemptId}`, 'GET');
  }

  async submitAssessmentAttempt(attemptId: string, answers: object): Promise<unknown> {
    await this.ensureRunning();
    if (!/^[0-9a-f]{32}$/.test(attemptId)) throw new Error('Invalid attempt ID.');
    return this.requestRaw(`/api/attempts/${attemptId}/submit`, 'POST', { answers });
  }

  // Phase 3.6 complete offline C++20 course.
  async getCppIndex(): Promise<unknown> { return this.requestRaw('/api/cpp','GET'); }
  async getJavaIndex(): Promise<unknown> { return this.requestRaw('/api/java','GET'); }
  async getCppChapter(id:string): Promise<unknown> {
    if (!/^cpp-(0[1-9]|1[0-8])$/.test(id)) throw new Error('Invalid C++ chapter ID');
    return this.requestRaw(`/api/cpp/${encodeURIComponent(id)}`,'GET');
  }
  async setCppProgress(id:string,completed:boolean): Promise<unknown> {
    if (!/^cpp-(0[1-9]|1[0-8])$/.test(id)) throw new Error('Invalid C++ chapter ID');
    return this.requestRaw(`/api/cpp/${encodeURIComponent(id)}/progress`,'POST',{completed});
  }
  async getCppConcept(id:string,term:string): Promise<unknown> {
    if (!/^cpp-(0[1-9]|1[0-8])$/.test(id)||!term||term.length>80) throw new Error('Invalid C++ concept request');
    return this.requestRaw(`/api/cpp-concept?chapter_id=${encodeURIComponent(id)}&term=${encodeURIComponent(term)}`,'GET');
  }

  // Phase 3.7 complete Java 17+ offline course.
  async getJavaChapter(id:string): Promise<unknown> {
    if (!/^java-(0[1-9]|1[0-8])$/.test(id)) throw new Error('Invalid Java chapter ID');
    return this.requestRaw(`/api/java/${encodeURIComponent(id)}`,'GET');
  }
  async setJavaProgress(id:string,completed:boolean): Promise<unknown> {
    if (!/^java-(0[1-9]|1[0-8])$/.test(id)) throw new Error('Invalid Java chapter ID');
    return this.requestRaw(`/api/java/${encodeURIComponent(id)}/progress`,'POST',{completed});
  }
  async getJavaConcept(id:string,term:string): Promise<unknown> {
    if (!/^java-(0[1-9]|1[0-8])$/.test(id)||!term||term.length>80) throw new Error('Invalid Java concept request');
    return this.requestRaw(`/api/java-concept?chapter_id=${encodeURIComponent(id)}&term=${encodeURIComponent(term)}`,'GET');
  }

  // Phase 3.5 complete offline C course.
  async getCIndex(): Promise<unknown> {
    await this.ensureRunning(); return this.requestRaw('/api/c', 'GET');
  }
  async getCChapter(id: string): Promise<unknown> {
    await this.ensureRunning();
    if (!/^c-(0[1-9]|1[0-7])$/.test(id)) throw new Error('Invalid C chapter ID.');
    return this.requestRaw(`/api/c/${id}`, 'GET');
  }
  async setCProgress(id: string, completed: boolean): Promise<unknown> {
    await this.ensureRunning();
    if (!/^c-(0[1-9]|1[0-7])$/.test(id)) throw new Error('Invalid C chapter ID.');
    return this.requestRaw(`/api/c/${id}/progress`, 'POST', {completed});
  }
  async getCConcept(id: string, term: string): Promise<unknown> {
    await this.ensureRunning();
    if (!/^c-(0[1-9]|1[0-7])$/.test(id) || !term.trim() || term.length>80)
      throw new Error('Invalid C glossary lookup.');
    return this.requestRaw(`/api/c-concept?chapter_id=${encodeURIComponent(id)}&term=${encodeURIComponent(term)}`, 'GET');
  }

  // Phase 3.4 Python curriculum. Do not accept arbitrary paths or URL segments.
  async getPythonIndex(): Promise<unknown> {
    await this.ensureRunning();
    return this.requestRaw('/api/python', 'GET');
  }

  async getPythonChapter(chapterId: string): Promise<unknown> {
    await this.ensureRunning();
    if (!/^python-(0[1-9]|1[0-8])$/.test(chapterId)) throw new Error('Invalid Python chapter ID.');
    return this.requestRaw(`/api/python/${chapterId}`, 'GET');
  }

  async setPythonProgress(chapterId: string, completed: boolean): Promise<unknown> {
    await this.ensureRunning();
    if (!/^python-(0[1-9]|1[0-8])$/.test(chapterId)) throw new Error('Invalid Python chapter ID.');
    return this.requestRaw(`/api/python/${chapterId}/progress`, 'POST', { completed });
  }

  async getPythonConcept(chapterId: string, term: string): Promise<unknown> {
    await this.ensureRunning();
    if (!/^python-(0[1-9]|1[0-8])$/.test(chapterId) || !term.trim() || term.length > 80) {
      throw new Error('Invalid Python glossary lookup.');
    }
    return this.requestRaw(`/api/python-concept?chapter_id=${encodeURIComponent(chapterId)}&term=${encodeURIComponent(term)}`,'GET');
  }

  async ollamaStatus(): Promise<unknown> {
    await this.ensureRunning();
    return this.requestRaw('/api/ai/status', 'GET', undefined, 7000);
  }

  async aiChat(payload: object): Promise<unknown> {
    await this.ensureRunning();
    return this.requestRaw('/api/ai/chat', 'POST', payload, 190000);
  }

  async warmupModel(model: string): Promise<unknown> {
    await this.ensureRunning();
    return this.requestRaw('/api/ai/warmup', 'POST', { model }, 135000);
  }

  async aiChatStream(payload: object, onText: (text: string) => void): Promise<{ model: string; mode: string; reply: string }> {
    await this.ensureRunning();
    if (!this.port) throw new Error('Local backend is not running.');
    const body = JSON.stringify(payload);
    const port = this.port;
    return new Promise((resolve, reject) => {
      let finished = false;
      let received = false;
      let failure: Error | undefined;
      let result: { model: string; mode: string; reply: string } | undefined;
      const endWithError = (error: Error) => {
        if (finished) return;
        finished = true;
        reject(error);
      };
      const req = http.request({
        hostname: '127.0.0.1', port, path: '/api/ai/stream', method: 'POST',
        timeout: 190000,
        headers: { 'Content-Type': 'application/json', 'Accept': 'text/event-stream',
                   'Content-Length': Buffer.byteLength(body) }
      }, response => {
        response.setEncoding('utf8');
        let buffer = '';
        let total = 0;
        let errorBody = '';
        const badStatus = (response.statusCode ?? 500) >= 400;
        response.on('data', (chunk: string) => {
          if (finished) return;
          total += Buffer.byteLength(chunk, 'utf8');
          if (total > 2 * 1024 * 1024) {
            endWithError(new Error('Local AI stream exceeded the maximum size.'));
            req.destroy();
            return;
          }
          if (badStatus) { errorBody += chunk; return; }
          // Normalize CRLF only after concatenating chunks, so split CRLF
          // boundaries cannot corrupt the SSE parser.
          buffer += chunk;
          buffer = buffer.replace(/\r\n/g, '\n');
          let split = buffer.indexOf('\n\n');
          while (split >= 0) {
            const frame = buffer.slice(0, split);
            buffer = buffer.slice(split + 2);
            const eventName = frame.match(/^event: (.+)$/m)?.[1];
            const dataLine = frame.split('\n').filter(line => line.startsWith('data: ')).map(line => line.slice(6)).join('\n');
            if (eventName && dataLine) {
              try {
                const data = JSON.parse(dataLine) as Record<string, unknown>;
                if (eventName === 'chunk' && typeof data.text === 'string') {
                  onText(data.text);
                } else if (eventName === 'done' && typeof data.reply === 'string'
                  && typeof data.model === 'string' && typeof data.mode === 'string') {
                  received = true;
                  result = { reply: data.reply, model: data.model, mode: data.mode };
                } else if (eventName === 'error') {
                  failure = new Error(typeof data.message === 'string' ? data.message : 'Local AI stream failed.');
                }
              } catch (error) {
                failure = error instanceof Error ? error : new Error('Malformed local AI event.');
              }
            }
            split = buffer.indexOf('\n\n');
          }
        });
        response.on('end', () => {
          if (finished) return;
          if (badStatus) { endWithError(new Error(`Backend HTTP ${response.statusCode}: ${errorBody.slice(0, 400)}`)); return; }
          if (failure) { endWithError(failure); return; }
          if (!received || !result) { endWithError(new Error('AI stream ended without a completed answer.')); return; }
          finished = true;
          resolve(result);
        });
        response.on('error', endWithError);
      });
      req.on('error', endWithError);
      req.on('timeout', () => req.destroy(new Error('Local AI response timed out. Try Quick mode.')));
      req.end(body);
    });
  }

  async checkHealth(): Promise<unknown> {
    await this.ensureRunning();
    return this.requestRaw('/health', 'GET');
  }

  dispose(): void {
    this.stopped = true;
    this.process?.kill();
    this.process = undefined;
    this.startPromise = undefined;
    this.port = undefined;
  }

  // Phase 3.8 reviewed R course. All learner code remains unexecuted.
  async getRIndex(): Promise<unknown> { return this.requestRaw('/api/r','GET'); }
  async getRChapter(id:string): Promise<unknown> {
    if (!/^r-(0[1-9]|1[0-7])$/.test(id)) throw new Error('Invalid R chapter ID');
    return this.requestRaw(`/api/r/${encodeURIComponent(id)}`,'GET');
  }
  async setRProgress(id:string,completed:boolean): Promise<unknown> {
    if (!/^r-(0[1-9]|1[0-7])$/.test(id)) throw new Error('Invalid R chapter ID');
    return this.requestRaw(`/api/r/${encodeURIComponent(id)}/progress`,'POST',{completed});
  }
  async getRConcept(id:string,term:string): Promise<unknown> {
    if (!/^r-(0[1-9]|1[0-7])$/.test(id)||!term||term.length>80) throw new Error('Invalid R definition request');
    return this.requestRaw(`/api/r-concept?chapter_id=${encodeURIComponent(id)}&term=${encodeURIComponent(term)}`,'GET');
  }

}
