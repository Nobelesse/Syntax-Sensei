import * as vscode from 'vscode';
import * as fs from 'node:fs';
import * as path from 'node:path';
import type { BackendManager } from './backend';

interface WebviewRequest {
  type?: string;
  lessonId?: string;
  completed?: boolean;
  requestId?: string;
  payload?: unknown;
  model?: string;
  theme?: string;
  courseId?: string;
  courseLessonId?: string;
  logicChapterId?: string;
  pythonChapterId?: string;
  cChapterId?: string;
  cppChapterId?: string;
  javaChapterId?: string;
  rChapterId?: string;
  itemId?: string;
  visitKind?: string;
  term?: string;
  assessmentId?: string;
  attemptId?: string;
  answers?: unknown;
}

interface EditorSelection {
  code: string;
  language: string;
}

export class SenseiPanel implements vscode.WebviewViewProvider {
  static readonly viewId = 'syntaxSensei.sidebar';
  private panel: vscode.WebviewPanel | undefined;
  private sidebarView: vscode.WebviewView | undefined;
  private selectedCode: EditorSelection | undefined;

  constructor(
    private readonly context: vscode.ExtensionContext,
    private readonly backend: BackendManager
  ) {}

  resolveWebviewView(view: vscode.WebviewView): void {
    this.sidebarView = view;
    this.configure(view.webview);
    view.onDidDispose(() => { if (this.sidebarView === view) this.sidebarView = undefined; });
  }

  openDashboard(): void {
    if (this.panel) {
      this.panel.reveal(vscode.ViewColumn.One);
      return;
    }
    const panel = vscode.window.createWebviewPanel(
      'syntaxSensei.dashboard', 'Syntax-Sensei • AI Coding Mentor', vscode.ViewColumn.One,
      { enableScripts: true, retainContextWhenHidden: true,
        localResourceRoots: [vscode.Uri.joinPath(this.context.extensionUri, 'dist', 'webview')] }
    );
    this.panel = panel;
    this.configure(panel.webview);
    panel.onDidDispose(() => { this.panel = undefined; });
  }

  explainSelectedCode(): void {
    const editor = vscode.window.activeTextEditor;
    const text = editor?.document.getText(editor.selection) ?? '';
    if (!text.trim()) {
      void vscode.window.showInformationMessage('Select code in the editor first, then run Syntax-Sensei: Explain Selected Code.');
      return;
    }
    if (text.length > 12000) {
      void vscode.window.showWarningMessage('Selection is longer than 12,000 characters. Select a smaller code sample.');
      return;
    }
    this.selectedCode = { code: text, language: editor!.document.languageId };
    const alreadyOpen = Boolean(this.panel);
    this.openDashboard();
    if (alreadyOpen && this.panel) {
      // Existing panels are initialized; new panels receive the selection after bootstrap.
      void this.panel.webview.postMessage({ type: 'editorSelection', data: this.selectedCode });
      this.selectedCode = undefined;
    }
  }

  private async broadcastLearningSummary(): Promise<void> {
    const data = await this.backend.getLearningSummary();
    const views = [this.panel?.webview, this.sidebarView?.webview].filter(
      (view): view is vscode.Webview => view !== undefined
    );
    await Promise.all(views.map(view => view.postMessage({ type: 'learningSummary', data })));
  }

  private configure(webview: vscode.Webview): void {
    webview.options = {
      enableScripts: true,
      localResourceRoots: [vscode.Uri.joinPath(this.context.extensionUri, 'dist', 'webview')]
    };
    webview.html = this.html(webview);
    webview.onDidReceiveMessage((message: unknown) => {
      void this.handleMessage(webview, message);
    });
  }

  private async handleMessage(webview: vscode.Webview, incoming: unknown): Promise<void> {
    if (!incoming || typeof incoming !== 'object') return;
    const message = incoming as WebviewRequest;
    const requestId = typeof message.requestId === 'string' && /^[a-zA-Z0-9_-]{1,40}$/.test(message.requestId)
      ? message.requestId : undefined;
    try {
      if (message.type === 'getThemePreference') {
        const saved = this.context.globalState.get<string>('syntaxSensei.themePreference', 'system');
        const theme = saved === 'dark' || saved === 'light' ? saved : 'system';
        await webview.postMessage({ type: 'themePreference', theme });
      } else if (message.type === 'setThemePreference') {
        if (message.theme !== 'dark' && message.theme !== 'light' && message.theme !== 'system') {
          throw new Error('Invalid appearance mode.');
        }
        await this.context.globalState.update('syntaxSensei.themePreference', message.theme);
        // Keep the dashboard panel and sidebar view in sync immediately.
        const targets = [this.panel?.webview, this.sidebarView?.webview].filter(
          (item): item is vscode.Webview => item !== undefined
        );
        await Promise.all(targets.map(target => target.postMessage({ type: 'themePreference', theme: message.theme, broadcast: true })));
      } else if (message.type === 'bootstrap') {
        const data = await this.backend.getBootstrap();
        await webview.postMessage({ type: 'bootstrap', data });
        if (this.panel?.webview === webview && this.selectedCode) {
          await webview.postMessage({ type: 'editorSelection', data: this.selectedCode });
          this.selectedCode = undefined;
        }
      } else if (message.type === 'updateProgress') {
        if (typeof message.lessonId !== 'string' || typeof message.completed !== 'boolean') {
          throw new Error('Malformed progress request.');
        }
        const data = await this.backend.updateProgress(message.lessonId, message.completed);
        await webview.postMessage({ type: 'progress', data });
        await this.broadcastLearningSummary();
      } else if (message.type === 'getLearningSummary') {
        const data = await this.backend.getLearningSummary();
        await webview.postMessage({ type: 'learningSummary', data });
      } else if (message.type === 'recordLearningVisit') {
        if (typeof message.courseId !== 'string' || typeof message.itemId !== 'string' ||
            typeof message.visitKind !== 'string') throw new Error('Invalid learning activity message.');
        await this.backend.recordLearningVisit(message.courseId, message.itemId, message.visitKind);
        await this.broadcastLearningSummary();
      } else if (message.type === 'getCourses') {
        const data = await this.backend.getCourses();
        await webview.postMessage({ type: 'courseCatalog', data });
      } else if (message.type === 'getCourse') {
        if (typeof message.courseId !== 'string') throw new Error('Missing course ID.');
        const data = await this.backend.getCourse(message.courseId);
        await webview.postMessage({ type: 'courseDetail', data });
      } else if (message.type === 'getCourseLesson') {
        if (typeof message.courseLessonId !== 'string') throw new Error('Missing lesson ID.');
        const data = await this.backend.getCourseLesson(message.courseLessonId);
        await webview.postMessage({ type: 'courseLesson', data });
      } else if (message.type === 'setCourseLessonProgress') {
        if (typeof message.courseLessonId !== 'string' || typeof message.completed !== 'boolean') {
          throw new Error('Invalid course lesson progress.');
        }
        const data = await this.backend.setCourseLessonProgress(message.courseLessonId, message.completed);
        await webview.postMessage({ type: 'courseProgress', data });
        await this.broadcastLearningSummary();
      } else if (message.type === 'getReviewedConcept') {
        if (typeof message.courseId !== 'string' || typeof message.term !== 'string') {
          throw new Error('Missing concept lookup values.');
        }
        const data = await this.backend.getReviewedConcept(message.courseId, message.term);
        await webview.postMessage({ type: 'courseConcept', data });
      } else if (message.type === 'getLogicIndex') {
        const data = await this.backend.getLogicIndex();
        await webview.postMessage({ type: 'logicIndex', data });
      } else if (message.type === 'getLogicChapter') {
        if (typeof message.logicChapterId !== 'string') throw new Error('Missing logic chapter ID.');
        const data = await this.backend.getLogicChapter(message.logicChapterId);
        await webview.postMessage({ type: 'logicChapter', data });
      } else if (message.type === 'setLogicProgress') {
        if (typeof message.logicChapterId !== 'string' || typeof message.completed !== 'boolean') {
          throw new Error('Invalid logic studied-marker request.');
        }
        const data = await this.backend.setLogicProgress(message.logicChapterId, message.completed);
        await webview.postMessage({ type: 'logicProgress', data });
        await this.broadcastLearningSummary();
      } else if (message.type === 'getLogicConcept') {
        if (typeof message.logicChapterId !== 'string' || typeof message.term !== 'string') {
          throw new Error('Invalid logic concept request.');
        }
        const data = await this.backend.getLogicConcept(message.logicChapterId, message.term);
        await webview.postMessage({ type: 'logicConcept', data });
      } else if (message.type === 'getCppIndex') {
        const data=await this.backend.getCppIndex();
        await webview.postMessage({type:'cppIndex',data});
      } else if (message.type === 'getCppChapter') {
        if(typeof message.cppChapterId!=='string') throw new Error('Invalid C++ chapter request.');
        const data=await this.backend.getCppChapter(message.cppChapterId);
        await webview.postMessage({type:'cppChapter',data});
      } else if (message.type === 'setCppProgress') {
        if(typeof message.cppChapterId!=='string'||typeof message.completed!=='boolean') throw new Error('Invalid C++ progress.');
        const data=await this.backend.setCppProgress(message.cppChapterId,message.completed);
        await webview.postMessage({type:'cppProgress',data});
        await this.broadcastLearningSummary();
      } else if (message.type === 'getCppConcept') {
        if(typeof message.cppChapterId!=='string'||typeof message.term!=='string') throw new Error('Invalid C++ glossary request.');
        const data=await this.backend.getCppConcept(message.cppChapterId,message.term);
        await webview.postMessage({type:'cppConcept',data});
      } else if (message.type === 'getRIndex') {
        const data=await this.backend.getRIndex();
        await webview.postMessage({type:'rIndex',data});
      } else if (message.type === 'getRChapter') {
        if(typeof message.rChapterId!=='string') throw new Error('Invalid R chapter request.');
        const data=await this.backend.getRChapter(message.rChapterId);
        await webview.postMessage({type:'rChapter',data});
      } else if (message.type === 'setRProgress') {
        if(typeof message.rChapterId!=='string'||typeof message.completed!=='boolean') throw new Error('Invalid R study progress.');
        const data=await this.backend.setRProgress(message.rChapterId,message.completed);
        await webview.postMessage({type:'rProgress',data});
        await this.broadcastLearningSummary();
      } else if (message.type === 'getRConcept') {
        if(typeof message.rChapterId!=='string'||typeof message.term!=='string') throw new Error('Invalid R glossary request.');
        const data=await this.backend.getRConcept(message.rChapterId,message.term);
        await webview.postMessage({type:'rConcept',data});
      } else if (message.type === 'getJavaIndex') {
        const data=await this.backend.getJavaIndex();
        await webview.postMessage({type:'javaIndex',data});
      } else if (message.type === 'getJavaChapter') {
        if(typeof message.javaChapterId!=='string') throw new Error('Invalid Java chapter request.');
        const data=await this.backend.getJavaChapter(message.javaChapterId);
        await webview.postMessage({type:'javaChapter',data});
      } else if (message.type === 'setJavaProgress') {
        if(typeof message.javaChapterId!=='string'||typeof message.completed!=='boolean') throw new Error('Invalid Java progress.');
        const data=await this.backend.setJavaProgress(message.javaChapterId,message.completed);
        await webview.postMessage({type:'javaProgress',data});
        await this.broadcastLearningSummary();
      } else if (message.type === 'getJavaConcept') {
        if(typeof message.javaChapterId!=='string'||typeof message.term!=='string') throw new Error('Invalid Java glossary request.');
        const data=await this.backend.getJavaConcept(message.javaChapterId,message.term);
        await webview.postMessage({type:'javaConcept',data});
      } else if (message.type === 'getCIndex') {
        const data = await this.backend.getCIndex();
        await webview.postMessage({type:'cIndex',data});
      } else if (message.type === 'getCChapter') {
        if (typeof message.cChapterId !== 'string') throw new Error('Invalid C chapter request.');
        const data = await this.backend.getCChapter(message.cChapterId);
        await webview.postMessage({type:'cChapter',data});
      } else if (message.type === 'setCProgress') {
        if (typeof message.cChapterId !== 'string' || typeof message.completed !== 'boolean') throw new Error('Invalid C study progress.');
        const data = await this.backend.setCProgress(message.cChapterId,message.completed);
        await webview.postMessage({type:'cProgress',data});
        await this.broadcastLearningSummary();
      } else if (message.type === 'getCConcept') {
        if (typeof message.cChapterId !== 'string' || typeof message.term !== 'string') throw new Error('Invalid C symbol lookup.');
        const data = await this.backend.getCConcept(message.cChapterId,message.term);
        await webview.postMessage({type:'cConcept',data});
      } else if (message.type === 'getPythonIndex') {
        const data = await this.backend.getPythonIndex();
        await webview.postMessage({type:'pythonIndex',data});
      } else if (message.type === 'getPythonChapter') {
        if (typeof message.pythonChapterId!=='string') throw new Error('Invalid Python chapter request.');
        const data = await this.backend.getPythonChapter(message.pythonChapterId);
        await webview.postMessage({type:'pythonChapter',data});
      } else if (message.type === 'setPythonProgress') {
        if (typeof message.pythonChapterId!=='string'||typeof message.completed!=='boolean') throw new Error('Invalid Python study progress.');
        const data = await this.backend.setPythonProgress(message.pythonChapterId,message.completed);
        await webview.postMessage({type:'pythonProgress',data});
        await this.broadcastLearningSummary();
      } else if (message.type === 'getPythonConcept') {
        if (typeof message.pythonChapterId!=='string'||typeof message.term!=='string') throw new Error('Invalid Python symbol lookup.');
        const data = await this.backend.getPythonConcept(message.pythonChapterId,message.term);
        await webview.postMessage({type:'pythonConcept',data});
      } else if (message.type === 'getAssessments') {
        const data = await this.backend.getAssessments();
        await webview.postMessage({ type: 'assessmentCatalog', data });
      } else if (message.type === 'getAssessmentOverview') {
        const data = await this.backend.getAssessmentOverview();
        await webview.postMessage({ type: 'assessmentOverview', data });
      } else if (message.type === 'getAssessmentHistory') {
        const data = await this.backend.getAssessmentHistory();
        await webview.postMessage({ type: 'assessmentHistory', data });
      } else if (message.type === 'startAssessment') {
        if (typeof message.assessmentId !== 'string') throw new Error('Missing assessment ID.');
        const data = await this.backend.createAssessmentAttempt(message.assessmentId);
        // Use trusted assessment metadata, never arbitrary names from the webview.
        const attemptData = data as { attempt?: {course_id?: string} };
        if (typeof attemptData.attempt?.course_id === 'string') {
          await this.backend.recordLearningVisit(attemptData.attempt.course_id, message.assessmentId, 'assessment');
        }
        await webview.postMessage({ type: 'assessmentStarted', data });
        await this.broadcastLearningSummary();
      } else if (message.type === 'getAssessmentAttempt') {
        if (typeof message.attemptId !== 'string') throw new Error('Missing attempt ID.');
        const data = await this.backend.getAssessmentAttempt(message.attemptId);
        await webview.postMessage({ type: 'assessmentLoaded', data });
      } else if (message.type === 'submitAssessment') {
        if (typeof message.attemptId !== 'string' || !message.answers ||
            typeof message.answers !== 'object' || Array.isArray(message.answers)) {
          throw new Error('Malformed assessment submission.');
        }
        const data = await this.backend.submitAssessmentAttempt(message.attemptId, message.answers);
        await webview.postMessage({ type: 'assessmentResult', data });
        await this.broadcastLearningSummary();
      } else if (message.type === 'aiStatus') {
        const data = await this.backend.ollamaStatus();
        await webview.postMessage({ type: 'aiStatus', data });
      } else if (message.type === 'aiWarmup') {
        if (typeof message.model !== 'string' || message.model.length > 120) {
          throw new Error('Invalid model selection for warm-up.');
        }
        const data = await this.backend.warmupModel(message.model);
        await webview.postMessage({ type: 'aiWarmup', data });
      } else if (message.type === 'aiChatStream') {
        if (!message.payload || typeof message.payload !== 'object' || Array.isArray(message.payload)) {
          throw new Error('Malformed streaming AI request.');
        }
        let pendingText = '';
        let timer: ReturnType<typeof setTimeout> | undefined;
        const flush = () => {
          if (!pendingText) return;
          const text = pendingText;
          pendingText = '';
          void webview.postMessage({ type: 'aiChunk', text, requestId });
        };
        try {
          const data = await this.backend.aiChatStream(message.payload, text => {
            pendingText += text;
            if (!timer) {
              timer = setTimeout(() => { timer = undefined; flush(); }, 100);
            }
          });
          if (timer) clearTimeout(timer);
          flush();
          await webview.postMessage({ type: 'aiResponse', data, requestId });
        } catch (error) {
          if (timer) clearTimeout(timer);
          flush();
          const reason = error instanceof Error ? error.message : String(error);
          // A malformed/truncated local SSE connection should not prevent an answer.
          // Retry at most once using the original stable JSON endpoint. The webview
          // clears any partial stream before the final response is posted.
          const recoverable = /Parse Error|HPE_|Malformed local AI event|invalid streaming response|AI stream ended without|stream ended before|socket hang up|ECONNRESET|premature close/i.test(reason);
          if (!recoverable) throw error;
          await webview.postMessage({ type: 'aiStreamRetry', requestId });
          try {
            const data = await this.backend.aiChat(message.payload);
            await webview.postMessage({ type: 'aiResponse', data, requestId });
          } catch (retryError) {
            const retryReason = retryError instanceof Error ? retryError.message : String(retryError);
            throw new Error(`Live streaming was interrupted and the reliable retry failed: ${retryReason}`);
          }
        }
      } else if (message.type === 'aiChat') {
        if (!message.payload || typeof message.payload !== 'object' || Array.isArray(message.payload)) {
          throw new Error('Malformed AI request.');
        }
        const data = await this.backend.aiChat(message.payload);
        await webview.postMessage({ type: 'aiResponse', data, requestId });
      } else if (message.type === 'openDashboard') {
        this.openDashboard();
      }
    } catch (error) {
      const reason = error instanceof Error ? error.message : String(error);
      const type = ['getLearningSummary','recordLearningVisit'].includes(message.type ?? '') ? 'learningError' : ['getAssessments','getAssessmentOverview','getAssessmentHistory','startAssessment','submitAssessment','getAssessmentAttempt'].includes(message.type ?? '') ? 'assessmentError' : ['getPythonIndex','getPythonChapter','setPythonProgress','getPythonConcept'].includes(message.type ?? '') ? 'pythonError' : ['getCppIndex','getCppChapter','setCppProgress','getCppConcept'].includes(message.type ?? '') ? 'cppError' : ['getRIndex','getRChapter','setRProgress','getRConcept'].includes(message.type ?? '') ? 'rError' : ['getJavaIndex','getJavaChapter','setJavaProgress','getJavaConcept'].includes(message.type ?? '') ? 'javaError' : ['getCIndex','getCChapter','setCProgress','getCConcept'].includes(message.type ?? '') ? 'cError' : ['getLogicIndex','getLogicChapter','setLogicProgress','getLogicConcept'].includes(message.type ?? '') ? 'logicError' : ['getCourses', 'getCourse', 'getCourseLesson', 'setCourseLessonProgress', 'getReviewedConcept'].includes(message.type ?? '')
        ? 'courseError' : ['aiChat', 'aiChatStream', 'aiStatus', 'aiWarmup'].includes(message.type ?? '')
        ? (message.type === 'aiWarmup' ? 'aiWarmupError' : 'aiError') : 'error';
      await webview.postMessage({ type, message: reason, requestId, operation: message.type });
    }
  }

  private html(webview: vscode.Webview): string {
    const target = path.join(this.context.extensionPath, 'dist', 'webview', 'index.html');
    if (!fs.existsSync(target)) {
      return `<!DOCTYPE html><html><body><h3>Syntax-Sensei UI not built</h3><p>Run <code>npm run build</code> in the project folder, then reload this extension.</p></body></html>`;
    }
    const folder = vscode.Uri.joinPath(this.context.extensionUri, 'dist', 'webview', 'assets');
    let html = fs.readFileSync(target, 'utf8');
    html = html.replace(/(src|href)="\.\/assets\/([^\"]+)"/g, (_match, attr: string, file: string) => {
      const uri = webview.asWebviewUri(vscode.Uri.joinPath(folder, file));
      return `${attr}="${uri}"`;
    });
    const policy = [
      "default-src 'none'",
      `img-src ${webview.cspSource} data:`,
      `font-src ${webview.cspSource}`,
      `style-src ${webview.cspSource} 'unsafe-inline'`,
      `script-src ${webview.cspSource}`
    ].join('; ');
    html = html.replace('</head>', `<meta http-equiv="Content-Security-Policy" content="${policy};"></head>`);
    return html;
  }
}
