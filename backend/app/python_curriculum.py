"""Read-only reviewed, offline Phase 3.4 Python curriculum and contextual glossary.

No untrusted code execution, network calls, or learner file access.
"""
from functools import lru_cache
from pathlib import Path
import json

from . import course_progress

CONTENT_PATH = Path(__file__).resolve().parents[1] / 'curriculum' / 'python_course.json'

# Cross-chapter definitions are stable, reviewed fallback entries for Explain This.
# A chapter-specific definition wins when the same symbol has a more local meaning.
GLOBAL_SYNTAX = [
    ('=', 'Assignment sign', 'Binds a target name to the value of an expression.', 'Store or update a reference to data.', 'Using = when you intended ==.'),
    ('==', 'Equality comparison', 'Compares two values for equality and returns a Boolean.', 'Branch according to value equality.', 'Confusing == with object identity is.'),
    ('!=', 'Not-equal comparison', 'Returns True when the two operands are not equal.', 'Test differing values.', 'Writing <> instead of !=.'),
    ('+=', 'Augmented addition assignment', 'Evaluates and updates a target by adding the right operand; mutable objects may be updated in place.', 'Update counters or accumulated values.', 'Assuming += and x = x + y are identical for all object types.'),
    ('+', 'Plus / addition operator', 'Adds numbers or combines compatible sequences, depending on operand types.', 'Compute totals or join sequences.', 'Trying to add a number directly to a string.'),
    ('-', 'Minus / subtraction operator', 'Subtracts numeric operands, or negates a numeric operand when unary.', 'Compute differences or negative values.', 'Assuming every object supports subtraction.'),
    ('*', 'Asterisk / multiplication operator', 'Multiplies compatible numbers; may repeat sequences, and also serves other syntax roles.', 'Compute products or repeat known sequences.', 'Mistaking * in a function parameter list for multiplication.'),
    ('**', 'Exponentiation operator', 'Raises the left operand to the power of the right operand.', 'Compute powers, squares and roots.', 'Using ^ to mean exponentiation; in Python ^ is bitwise XOR.'),
    ('/', 'True division operator', 'Performs division and normally returns a float for integer operands.', 'Calculate quotients.', 'Expecting integer truncation from /.'),
    ('//', 'Floor division operator', 'Divides and rounds down toward negative infinity for numeric operands.', 'Compute floor quotients or chunk indices.', 'Assuming -3 // 2 equals -1.'),
    ('%', 'Modulo / remainder operator', 'Returns the remainder consistent with Python floor-division rules.', 'Check cycles, parity or modular relationships.', 'Assuming the sign behavior is the same as every other language.'),
    ('()', 'Parentheses', 'Group expressions, call functions or denote an empty tuple in some contexts.', 'Control order and pass function arguments.', 'Assuming every pair of parentheses means a function call.'),
    ('[]', 'Square brackets', 'Denote list displays, indexing, slicing or type parameters depending on context.', 'Construct or access sequence data.', 'Using an index outside the available range.'),
    ('{}', 'Curly braces', 'Denote dictionary or set displays; {} alone creates an empty dictionary.', 'Create mappings and sets.', 'Assuming {} creates an empty set; use set() instead.'),
    (':', 'Colon', 'Introduces an indented suite after a compound statement, a mapping key/value separator, or a slice separator.', 'Show block structure and delimit elements.', 'Forgetting required indentation after a block header.'),
    (',', 'Comma', 'Separates arguments, collection elements or expression components.', 'List multiple items clearly.', 'Accidentally making a single-item tuple without understanding the comma.'),
    ('.', 'Dot / attribute access', 'Looks up an attribute or method on an object.', 'Access object capabilities.', 'Assuming a misspelled attribute silently works.'),
    ('#', 'Hash / comment marker', 'Starts a comment outside quoted text.', 'Document code for people reading it.', 'Expecting comments to execute.'),
    ('@', 'At-sign / decorator marker', 'Introduces decorator syntax immediately above a definition.', 'Apply a decorator to a function or class.', 'Confusing decorator syntax with multiplication.'),
    ('->', 'Return type annotation arrow', 'Introduces the documented return type in a function declaration.', 'Communicate return-type intent.', 'Assuming annotations alone enforce runtime types.'),
    (':=', 'Walrus / assignment expression', 'Assigns a value as part of an expression.', 'Avoid repeating a computation in suitable expressions.', 'Using := instead of = in ordinary assignment statements.'),
    ('...', 'Ellipsis literal', 'The Ellipsis singleton value, sometimes used as a placeholder or indexing marker.', 'Express a deliberate placeholder or advanced indexing.', 'Assuming it executes an unfinished function.'),
    ('is', 'Identity comparison keyword', 'Tests whether two references point to the same object.', 'Compare explicitly with None or test object identity.', 'Using is to compare numeric or text values.'),
    ('in', 'Membership keyword', 'Tests containment or forms iteration syntax in a for loop.', 'Check membership and iterate.', 'Confusing containment with substring equality.'),
    ('not', 'Logical negation keyword', 'Reverses an expression truth value.', 'Express the opposite condition.', 'Applying it to mean bitwise inversion.'),
    ('and', 'Logical conjunction keyword', 'Short-circuits and returns an operand depending on truthiness.', 'Combine conditions with short-circuit behavior.', 'Assuming it always returns True or False.'),
    ('or', 'Logical disjunction keyword', 'Short-circuits and returns an operand depending on truthiness.', 'Express alternatives and conditional defaults.', 'Assuming it always returns True or False.'),
    ('def', 'Function definition keyword', 'Introduces a named function and its body.', 'Create reusable behavior.', 'Calling a function before defining it in executed code.'),
    ('return', 'Return statement keyword', 'Stops a function and yields a result to its caller.', 'Produce reusable function outputs.', 'Using print as a replacement for return.'),
    ('for', 'For-loop keyword', 'Iterates over an iterable, binding each successive element to the loop target.', 'Process a collection or sequence.', 'Assuming the iteration variable has an independent copy of a mutable object.'),
    ('while', 'While-loop keyword', 'Repeats a block while its condition remains truthy.', 'Repeat work until a state changes.', 'Creating a loop that never reaches its termination condition.'),
    ('if', 'Conditional keyword', 'Runs an indented block only if its expression is truthy.', 'Choose actions based on current data.', 'Forgetting a colon after a block header.'),
    ('else', 'Alternative-branch keyword', 'Introduces the alternative branch of a matching conditional, loop or try structure.', 'Handle the remaining outcome.', 'Misaligning else indentation with its matching statement.'),
    ('import', 'Module import keyword', 'Loads and binds module names or selected module objects.', 'Reuse standard-library and project code.', 'Naming your own file after an unrelated standard-library module.'),
    ('from', 'Import-source keyword', 'Introduces the module path in from ... import syntax.', 'Import selected objects.', 'Assuming a relative import always works outside its package.'),
    ('as', 'Alias / context binding keyword', 'Binds a name in import, with or except clauses.', 'Give imported objects or managed resources useful names.', 'Assuming as creates a new copy of the source object.'),
    ('with', 'Context-manager keyword', 'Enters a managed scope that performs cleanup when exiting.', 'Safely handle resources including open files.', 'Assuming it prevents all exceptions.'),
    ('try', 'Exception-handling keyword', 'Introduces a block that may be paired with handlers and cleanup.', 'Respond to expected failures.', 'Catching all exceptions without understanding them.'),
    ('except', 'Exception-handler keyword', 'Matches and handles a specified raised exception.', 'Deal with known error cases.', 'Using a broad except when a narrow exception would do.'),
    ('finally', 'Cleanup-clause keyword', 'Defines cleanup code that normally runs as control leaves a try statement.', 'Release resources and complete cleanup steps.', 'Putting return in finally and suppressing another outcome.'),
    ('None', 'None singleton', 'Represents the deliberate absence of a value.', 'Distinguish missing results from real values.', 'Using == None when is None is clearer.'),
    ('True', 'Boolean true literal', 'The built-in Boolean value representing truth.', 'Represent a condition that is true.', 'Putting True in quotation marks when a Boolean is required.'),
    ('False', 'Boolean false literal', 'The built-in Boolean value representing falsehood.', 'Represent a condition that is false.', 'Putting False in quotation marks when a Boolean is required.'),
    ('lambda', 'Anonymous function expression', 'Creates a small expression-bodied function object.', 'Pass brief callbacks where readability permits.', 'Using lambda for multi-statement workflows.'),
    ('yield', 'Generator suspension keyword', 'Emits a value while preserving generator execution state.', 'Create lazy iterators.', 'Expecting yield to behave exactly like return.'),
    ('async', 'Asynchronous definition keyword', 'Introduces coroutine functions or asynchronous blocks.', 'Express nonblocking cooperative operations.', 'Assuming async automatically creates a new thread.'),
    ('await', 'Coroutine wait keyword', 'Suspends a coroutine until an awaitable completes.', 'Coordinate asynchronous operations.', 'Using await outside an appropriate asynchronous context.'),
    ('__name__', 'Module name variable', 'Holds the current module name; equals __main__ when executed as the main script.', 'Guard command-line entry points.', 'Assuming imported modules have __name__ equal to __main__.'),
    ('__init__', 'Object initialization method', 'Instance initialization hook typically invoked by class construction.', 'Set initial instance attributes.', 'Returning a non-None value from __init__.'),
    ('%', 'Modulo / remainder operator', 'Returns the remainder from floor division.', 'Express modular arithmetic.', 'Misapplying Python modulo to another language’s rules.'),
]
# Deduplicate without changing the deliberately authored order.
GLOBAL_SYNTAX = list({row[0]: row for row in GLOBAL_SYNTAX}.values())


@lru_cache(maxsize=1)
def curriculum() -> dict:
    source = json.loads(CONTENT_PATH.read_text(encoding='utf-8'))
    if source.get('schema_version') != 1 or source.get('course_id') != 'python':
        raise ValueError('Unexpected Python curriculum schema')
    chapters = source.get('chapters', [])
    if len(chapters) != 18 or len({c['id'] for c in chapters}) != 18:
        raise ValueError('Expected 18 unique Python chapters')
    for number, chapter in enumerate(chapters, 1):
        if chapter['id'] != f'python-{number:02d}':
            raise ValueError('Unstable Python chapter identifier')
        if len(chapter['sections']) != 4 or len(chapter['examples']) != 3:
            raise ValueError('Incomplete theory or examples')
        if len(chapter['exercises']) != 3 or len(chapter['concepts']) < 6:
            raise ValueError('Incomplete exercises or glossary')
    return source


def chapter_by_id(chapter_id: str) -> dict | None:
    return next((chapter for chapter in curriculum()['chapters'] if chapter['id'] == chapter_id), None)


def index() -> dict:
    course = curriculum()
    return {'course_id': 'python', 'title': course['title'], 'edition': course['edition'],
            'chapters': [{'id': c['id'], 'title': c['title'], 'sequence': c['sequence'],
                          'level': c['level'], 'objectives': c['outcomes'],
                          'section_count': len(c['sections']), 'example_count': len(c['examples']),
                          'exercise_count': len(c['exercises']), 'status': 'reviewed_available'}
                         for c in course['chapters']],
            'capstone': course['capstone'], 'assessment_policy': course['assessment_policy'],
            'completion_policy': course['progress_policy'],
            'studied_ids': [x for x in course_progress.completed_ids('python') if chapter_by_id(x)]}


def concept_for(chapter_id: str, term: str) -> dict | None:
    chapter = chapter_by_id(chapter_id)
    if not chapter:
        return None
    requested = term.strip().casefold()
    local = next((c for c in chapter['concepts'] if c['term'].casefold() == requested), None)
    if local is not None:
        return local
    for index, row in enumerate(GLOBAL_SYNTAX, 1):
        symbol, name, meaning, why, common_mistake = row
        if symbol.casefold() == requested:
            return {'id': f'{chapter_id}-global-{index}', 'term': symbol, 'name': name,
                    'meaning': meaning, 'why': why, 'common_mistake': common_mistake,
                    'example': 'See the related reviewed code examples in this Python course.'}
    return None
