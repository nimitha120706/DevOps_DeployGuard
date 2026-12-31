# Selenium UI tests (Maven + Java)

Requires Chrome and a running app (`docker compose` or NodePort **30080**).

```bash
cd selenium-tests
mvn -Dtest.baseUrl=http://127.0.0.1:5000 \
   -Dtest.login.user=civictrack-demo \
   -Dtest.login.password='DeployGuard@2025' \
   test
```

`LoginAutomationTest` drives Chrome headless: valid login → dashboard, invalid credentials, empty fields, logout. Jenkins starts the app then runs the same Maven goal.

For Kubernetes NodePort:

```bash
mvn -Dtest.baseUrl=http://127.0.0.1:30080 test
```