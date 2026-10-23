# API Contract Watch

A dependency-free Python CLI that detects selected breaking changes between OpenAPI 3 JSON specifications.
Use it to surface API contract changes during code review or CI checks.

## Requirements

Python 3.10 or later. No third-party packages are required.

## Quick start

```bash
python3 contract_watch.py examples/before.json examples/after.json
```

The example adds a required `tenant` query parameter. The report includes a
`required_parameter_added` finding and the command exits with status `1`.

```json
{
  "breaking_changes": [
    {
      "kind": "required_parameter_added",
      "location": "GET /orders query:tenant"
    }
  ],
  "unresolved_references": [],
  "scope": "paths, operations, required parameters/body, response status removal; schema compatibility is not evaluated"
}
```

## Supported checks

- Removed paths and HTTP operations.
- Added or newly required parameters.
- Request bodies that become required.
- Removed response status codes.

Path-level and operation-level parameters are combined by location and name;
operation-level definitions override matching path-level definitions.

## Exit codes

| Code | Meaning |
|---|---|
| `0` | No supported breaking changes or unresolved references were found. |
| `1` | At least one supported breaking change was found. |
| `2` | Invalid input, a file error, or unresolved references without another detected breaking change. |

## Scope

Input must be JSON with an OpenAPI 3 version and a `paths` object. Schema type
changes, enum narrowing, authentication requirements, media types, callbacks,
and webhook definitions are outside the comparison scope. References are reported
but not resolved. A zero exit code covers only the supported checks; it is not
a guarantee of complete API compatibility.

## Tests

```bash
python3 -m unittest -v
```

## Docker

```bash
docker build -t api-contract-watch .
docker run --rm -v "$PWD/examples:/specs:ro" api-contract-watch \
  /specs/before.json /specs/after.json
```

## License

MIT. See [LICENSE](LICENSE).
