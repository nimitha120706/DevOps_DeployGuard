# Selenium UI tests (Maven + Java)

Requires Chrome and a running app (`docker compose` or NodePort **30080**).

```bash
cd selenium-tests
mvn -Dtest.baseUrl=http://127.0.0.1:5000 test
```

For Kubernetes NodePort:

```bash
mvn -Dtest.baseUrl=http://127.0.0.1:30080 test
```