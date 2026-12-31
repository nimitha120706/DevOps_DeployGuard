// DeployGuard 2.0 — requires a Linux agent with sh, docker, python3 (see docs/JENKINS.md).
pipeline {
    agent any

    parameters {
        booleanParam(
            name: 'DEPLOY_HA_PROFILE',
            defaultValue: false,
            description: 'Helm: PostgreSQL + 2 replicas (values-ha.yaml). Default is single-replica SQLite PVC.'
        )
        string(
            name: 'SONAR_CREDENTIALS_ID',
            defaultValue: 'SonarQube',
            description: 'Jenkins SonarQube server configuration id (analysis + quality gate).'
        )
        string(
            name: 'DOCKERHUB_CREDENTIALS_ID',
            defaultValue: 'DOCKERHUB_CREDENTIALS',
            description: 'Jenkins username/password credential for Docker Hub push.'
        )
        string(
            name: 'SLACK_WEBHOOK_CREDENTIALS_ID',
            defaultValue: 'SLACK_WEBHOOK_URL',
            description: 'Jenkins secret text credential containing the Slack incoming webhook URL.'
        )
    }

    environment {
        DOCKER_HUB_REPO    = 'deployguard-civictrack'
        DOCKER_LOCAL_NAME  = 'civictrack'
        DOCKER_IMAGE_TAG   = "${env.BUILD_NUMBER ?: '2.0.0'}"
        HELM_RELEASE       = 'civictrack'
        HELM_NAMESPACE     = 'deployguard'
        SONAR_PROJECT      = 'deployguard-civictrack'
        COMPOSE_URL        = 'http://127.0.0.1:5000'
        K8S_NODEPORT_URL   = 'http://127.0.0.1:30080'
        DEMO_LOGIN_USER    = 'civictrack-demo'
        DEMO_LOGIN_PASSWORD = 'DeployGuard@2025'
    }

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Python dependencies') {
            steps {
                sh 'python3 -m pip install --user -r requirements.txt'
            }
        }

        stage('pytest') {
            steps {
                sh 'mkdir -p reports && python3 -m pytest tests/ -v --junitxml=reports/junit-pytest.xml'
            }
        }

        stage('Docker build') {
            steps {
                sh """
                    docker build \\
                      -t ${DOCKER_LOCAL_NAME}:${DOCKER_IMAGE_TAG} \\
                      -t ${DOCKER_LOCAL_NAME}:latest \\
                      .
                """
            }
        }

        stage('Compose up & Newman') {
            when { expression { return sh(script: 'command -v docker && command -v newman', returnStatus: true) == 0 } }
            steps {
                sh '''
                    set -e
                    docker compose down -v || true
                    docker compose up -d --build --wait
                    chmod +x scripts/wait-for-health.sh
                    scripts/wait-for-health.sh "${COMPOSE_URL}"
                    newman run postman/DeployGuard.postman_collection.json \
                      --env-var baseUrl="${COMPOSE_URL}" \
                      --reporters cli,junit \
                      --reporter-junit-export reports/newman.xml \
                      --bail
                '''
            }
            // Compose stays up for Selenium when Kubernetes is not used — see resolve-e2e-url.sh / pipeline post
        }

        stage('SonarQube analysis & quality gate') {
            steps {
                script {
                    if (sh(script: 'command -v sonar-scanner', returnStatus: true) != 0) {
                        echo 'sonar-scanner not on PATH — skipping SonarQube stages'
                        return
                    }
                    try {
                        withSonarQubeEnv("${params.SONAR_CREDENTIALS_ID}") {
                            sh """
                                sonar-scanner \\
                                  -Dproject.settings=sonar-project.properties \\
                                  -Dsonar.projectKey=${SONAR_PROJECT}
                            """
                            timeout(time: 5, unit: 'MINUTES') {
                                waitForQualityGate abortPipeline: true
                            }
                        }
                    } catch (org.jenkinsci.plugins.credentialsbinding.impl.CredentialNotFoundException e) {
                        echo "SonarQube skipped — configure Jenkins SonarQube server id ${params.SONAR_CREDENTIALS_ID}."
                    }
                }
            }
        }

        stage('Docker Hub push') {
            steps {
                script {
                    try {
                        withCredentials([
                            usernamePassword(
                                credentialsId: "${params.DOCKERHUB_CREDENTIALS_ID}",
                                usernameVariable: 'DH_USER',
                                passwordVariable: 'DH_PASS'
                            )
                        ]) {
                            sh """
                                set -e
                                FULL_IMAGE="\${DH_USER}/${DOCKER_HUB_REPO}:${DOCKER_IMAGE_TAG}"
                                echo "\$DH_PASS" | docker login -u "\$DH_USER" --password-stdin
                                docker tag ${DOCKER_LOCAL_NAME}:${DOCKER_IMAGE_TAG} "\$FULL_IMAGE"
                                docker push "\$FULL_IMAGE"
                                echo "\$FULL_IMAGE" > reports/docker-image.txt
                            """
                        }
                    } catch (org.jenkinsci.plugins.credentialsbinding.impl.CredentialNotFoundException e) {
                        echo "Docker Hub push skipped — add Jenkins credential id ${params.DOCKERHUB_CREDENTIALS_ID} (username/password)."
                    }
                }
            }
        }

        stage('Helm deploy') {
            when { expression { return sh(script: 'command -v helm && command -v kubectl', returnStatus: true) == 0 } }
            steps {
                sh """
                    set -e
                    REPO="${DOCKER_LOCAL_NAME}"
                    PULL_POLICY=Never
                    if [ -f reports/docker-image.txt ]; then
                      REPO=\$(cut -d: -f1 reports/docker-image.txt)
                      PULL_POLICY=IfNotPresent
                    fi
                    kubectl apply -f k8s/namespace.yaml
                    HELM_SET_REPLICAS=""
                    HELM_VALUES_FILE=""
                    if [ "${params.DEPLOY_HA_PROFILE}" = "true" ]; then
                      HELM_VALUES_FILE="-f helm/deployguard/values-ha.yaml"
                      echo "Helm HA profile: PostgreSQL + 2 replicas"
                    else
                      HELM_SET_REPLICAS="--set replicaCount=1"
                    fi
                    helm upgrade --install ${HELM_RELEASE} ./helm/deployguard \\
                      -n ${HELM_NAMESPACE} --create-namespace \\
                      \${HELM_VALUES_FILE} \\
                      --set image.repository="\${REPO}" \\
                      --set image.tag="${DOCKER_IMAGE_TAG}" \\
                      --set image.pullPolicy="\${PULL_POLICY}" \\
                      \${HELM_SET_REPLICAS} \\
                      --wait --timeout 5m
                """
            }
        }

        stage('Selenium (Maven)') {
            when { expression { return sh(script: 'command -v mvn', returnStatus: true) == 0 } }
            steps {
                sh '''
                    set -e
                    chmod +x scripts/resolve-e2e-url.sh scripts/wait-for-health.sh
                    export COMPOSE_URL K8S_NODEPORT_URL
                    BASE_URL=$(scripts/resolve-e2e-url.sh)
                    echo "Selenium base URL: $BASE_URL"
                    cd selenium-tests
                    mvn -B \
                      -Dtest.baseUrl="$BASE_URL" \
                      -Dtest.login.user="${DEMO_LOGIN_USER:-civictrack-demo}" \
                      -Dtest.login.password="${DEMO_LOGIN_PASSWORD:-DeployGuard@2025}" \
                      test
                '''
            }
        }

        stage('Verify deployment') {
            steps {
                sh '''
                    set -e
                    chmod +x scripts/resolve-e2e-url.sh
                    export COMPOSE_URL K8S_NODEPORT_URL
                    BASE_URL=$(scripts/resolve-e2e-url.sh)
                    scripts/wait-for-health.sh "$BASE_URL"
                    echo "VERIFY_OK=$BASE_URL" > reports/verify-url.txt
                '''
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
            sh 'docker compose down -v || true'
        }
        success {
            script {
                sendSlackNotification('succeeded')
            }
        }
        failure {
            script {
                sendSlackNotification('failed')
            }
        }
    }
}

void sendSlackNotification(String status) {
    try {
        withCredentials([
            string(credentialsId: "${params.SLACK_WEBHOOK_CREDENTIALS_ID}", variable: 'SLACK_WEBHOOK_URL')
        ]) {
            sh(
                script: """
                    curl -fsS -X POST -H 'Content-type: application/json' \
                      --data '{"text":"DeployGuard #${env.BUILD_NUMBER} ${status}: ${env.BUILD_URL}"}' \
                      "\${SLACK_WEBHOOK_URL}"
                """,
                returnStatus: false
            )
        }
    } catch (org.jenkinsci.plugins.credentialsbinding.impl.CredentialNotFoundException e) {
        echo "Slack skipped — secret text credential ${params.SLACK_WEBHOOK_CREDENTIALS_ID} not configured."
    } catch (Throwable err) {
        echo "Slack notification failed (non-fatal): ${err}"
    }
}