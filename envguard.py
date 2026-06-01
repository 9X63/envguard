#!/usr/bin/env python3
"""envguard: Validate environment variables before application startup. Define required vars in YAML or inline."""

import os, re, sys, json

VALIDATORS = {
    'url': lambda v: v.startswith(('http://', 'https://')) or 'must start with http:// or https://',
    'email': lambda v: '@' in v and '.' in v.split('@')[1] if '@' in v else 'must be a valid email',
    'port': lambda v: v.isdigit() and 1 <= int(v) <= 65535 or 'must be a number between 1-65535',
    'path': lambda v: os.path.isabs(v) or 'must be an absolute path',
    'uuid': lambda v: re.match(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', v, re.I) is not None or 'must be a valid UUID',
    'integer': lambda v: v.lstrip('-').isdigit() or 'must be an integer',
    'boolean': lambda v: v.lower() in ('true', 'false', '1', '0', 'yes', 'no') or 'must be a boolean',
    'semver': lambda v: re.match(r'^\d+\.\d+\.\d+', v) is not None or 'must be semver format (X.Y.Z)',
}

def load_rules(path):
    if path.endswith('.json'):
        return json.load(open(path))
    # Simple inline format: KEY=type:required
    rules = {}
    for line in open(path):
        line = line.strip()
        if not line or line.startswith('#'): continue
        if '=' in line:
            parts = line.split('=', 1)
            name = parts[0].strip()
            rest = parts[1].strip()
            vtype = 'string'
            required = False
            default = None
            if ':' in rest:
                vtype, _, rest2 = rest.partition(':')
                required = rest2.strip().lower() == 'true'
            else:
                required = rest.strip().lower() == 'true'
            rules[name] = {'type': vtype, 'required': required, 'default': default}
    return rules

def validate(rules, silent=False):
    errors = []
    for key, spec in rules.items():
        value = os.environ.get(key, spec.get('default', ''))
        if spec.get('required') and not value:
            errors.append(f"MISSING: {key} is required but not set")
            continue
        if not value: continue
        vtype = spec.get('type', 'string')
        if vtype in VALIDATORS:
            result = VALIDATORS[vtype](value)
            if isinstance(result, str):
                errors.append(f"INVALID: {key}={value} - {result}")
    return errors

def main():
    import argparse
    p = argparse.ArgumentParser(description='Validate environment variables before startup')
    p.add_argument('rules', help='Rules file (.json or .env format)')
    p.add_argument('--json', action='store_true', help='JSON output')
    p.add_argument('--export', help='Generate .env.example from rules')
    args = p.parse_args()

    rules = load_rules(args.rules)

    if args.export:
        with open(args.export, 'w') as f:
            for key, spec in rules.items():
                f.write(f"# Type: {spec.get('type', 'string')}, Required: {spec.get('required', False)}\n")
                f.write(f"#{spec.get('description', '')}\n" if spec.get('description') else '')
                f.write(f"{key}={spec.get('default', '')}\n")
        print(f"Exported {len(rules)} rules to {args.export}")
        return

    errors = validate(rules)
    if args.json:
        print(json.dumps({"valid": len(errors) == 0, "errors": errors}, indent=2))
    else:
        if errors:
            for e in errors: print(f"  [FAIL] {e}")
            sys.exit(1)
        else:
            print("  [PASS] All environment variables validated")

if __name__ == '__main__': main()
