"""Conservative OpenAPI 3 JSON comparator. Standard library only."""
import argparse
import json
import sys

METHODS = {'get', 'put', 'post', 'delete', 'options', 'head', 'patch', 'trace'}


def compare(old, new):
    for document in (old, new):
        if not isinstance(document, dict) or not str(document.get('openapi', '')).startswith('3.'):
            raise ValueError('Both documents must be OpenAPI 3 JSON objects')
        if not isinstance(document.get('paths'), dict):
            raise ValueError('paths must be an object')
    findings = []
    def add(kind, location):
        findings.append({'kind': kind, 'location': location})
    for path, before in old['paths'].items():
        after = new['paths'].get(path)
        if after is None:
            add('path_removed', path)
            continue
        for method in METHODS & before.keys():
            location = f'{method.upper()} {path}'
            if method not in after:
                add('operation_removed', location)
                continue
            left, right = before[method], after[method]
            def parameters(item, operation):
                return {(p['in'], p['name']): p for p in
                        item.get('parameters', []) + operation.get('parameters', []) if '$ref' not in p}
            a, b = parameters(before, left), parameters(after, right)
            for key, parameter in b.items():
                if parameter.get('required') and not a.get(key, {}).get('required'):
                    add('required_parameter_added', f'{location} {key[0]}:{key[1]}')
            if right.get('requestBody', {}).get('required') and not left.get('requestBody', {}).get('required'):
                add('request_body_became_required', location)
            for status in left.get('responses', {}):
                if status not in right.get('responses', {}):
                    add('response_removed', f'{location} {status}')
    return sorted(findings, key=lambda x: (x['location'], x['kind']))


def limitations(document):
    refs = []
    def visit(node, location=''):
        if isinstance(node, dict):
            if '$ref' in node:
                refs.append(location)
            for key, value in node.items():
                visit(value, location + '/' + key)
        elif isinstance(node, list):
            for i, value in enumerate(node):
                visit(value, f'{location}/{i}')
    visit(document)
    return refs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    args = parser.parse_args()
    try:
        with open(args.before, encoding='utf-8') as f:
            old = json.load(f)
        with open(args.after, encoding='utf-8') as f:
            new = json.load(f)
        changes = compare(old, new)
        references = limitations(old) + limitations(new)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        print(f'Invalid input: {exc}', file=sys.stderr)
        return 2
    print(json.dumps({'breaking_changes': changes, 'unresolved_references': references,
                      'scope': 'paths, operations, required parameters/body, response status removal; schema compatibility is not evaluated'}, indent=2))
    return 1 if changes else (2 if references else 0)


if __name__ == '__main__':
    raise SystemExit(main())
