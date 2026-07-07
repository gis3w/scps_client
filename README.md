# scps-client

Python client for the ENEA **Smart City Platform Specification (SCPS) Communication 2.0**
`UrbanDatasetGateway` REST web service.

Reference: <https://smartcityplatform.enea.it/#/it/specification/communication/2.0/index.html>

## Installation

```bash
pip install -e .
# or with dev dependencies
pip install -e ".[dev]"
```

## Quick start

```python
from scps_client import UrbanDatasetGatewayClient

BASE = "https://scp.example.org/webservices/rest/"

with UrbanDatasetGatewayClient(BASE, username="user", password="pwd") as c:
    c.test()
    c.login()

    ud = {"UrbanDataset": {"specification": {}, "context": {}, "values": {}}}
    c.push(
        "SCP-1_SmartBuildingCasaccia-3_SmartBuildingAnomalies-1.0_20180125120000",
        ud,
    )

    last = c.last_request(
        "SCP-1_SmartBuildingCasaccia-3_SmartBuildingAnomalies-1.0_20180125120000"
    )
    print(last.dataset)
```

## Supported methods

| Client method | WS method (SCPS 2.0) |
|---|---|
| `test()` | `test` |
| `login()` | `login` |
| `is_alive()` | `isAlive` |
| `logout()` | `logout` |
| `push()` | `push` |
| `basic_request()` | `basicRequest` |
| `last_request()` | `lastRequest` |
| `specific_request()` | `specificRequest` |
| `searching_request()` | `searchingRequest` |
| `searching_by_property_request()` | `searchingByPropertyRequest` |
| `deep_searching_request()` | `deepSearchingRequest` |
| `delete()` | `delete` |
| `push_with_best_practice()` | test → isAlive → login → push (Appendix B.1) |

## Testing

```bash
pytest
```

## License

MIT
