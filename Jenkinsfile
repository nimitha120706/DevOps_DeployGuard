pipeline {
    agent any

    environment {
        DOCKER_HUB_REPO    = 'deployguard-civictrack'
        DOCKER_LOCAL_NAME  = 'civictrack'
        DOCKER_IMAGE_TAG   = "${env.BUILD_NUMBER ?: '2.0.0'}"
        HELM_RELEASE       = 'civictrack'
        HELM_NAMESPACE     = 'deployguard'
        SONAR_PROJECT      = 'deployguard-civictrack'
        COMPOSE_URL        = 'http://127.0.0.1:5000'
        K8S_NODEPORT_URL   = 'http://127.0.0.1:30080'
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
            post {
                always {
                    sh 'docker compose down -v || true'
                }
            }
        }

        stage('SonarQube analysis') {
            when { expression { return sh(script: 'command -v sonar-scanner', returnStatus: true) == 0 } }
            steps {
                withSonarQubeEnv('SonarQube') {
                    sh """
                        sonar-scanner \\
                          -Dproject.settings=sonar-project.properties \\
                          -Dsonar.projectKey=${SONAR_PROJECT}
                    """
                }
            }
        }

        stage('Sonar quality gate') {
            when { expression { return env.SONAR_AUTH_TOKEN != null } }
            steps {
                timeout(time: 5, unit: 'MINUTES') {
                    waitForQualityGate abortPipeline: true
                }
            }
        }

        stage('Docker Hub push') {
            when { expression { return env.DOCKERHUB_CREDENTIALS != null } }
            steps {
                withCredentials([usernamePassword(credentialsId: 'DOCKERHUB_CREDENTIALS', usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
                    sh """
                        set -e
                        FULL_IMAGE="\${DH_USER}/${DOCKER_HUB_REPO}:${DOCKER_IMAGE_TAG}"
                        echo "\$DH_PASS" | docker login -u "\$DH_USER" --password-stdin
                        docker tag ${DOCKER_LOCAL_NAME}:${DOCKER_IMAGE_TAG} "\$FULL_IMAGE"
                        docker push "\$FULL_IMAGE"
                        echo "\$FULL_IMAGE" > reports/docker-image.txt
                    """
                }
            }
        }

        stage('Helm deploy') {
            when { expression { return sh(script: 'command -v helm && command -v kubectl', returnStatus: true) == 0 } }
            steps {
                sh '''
                    set -e
                    REPO="${DOCKER_LOCAL_NAME}"
                    PULL_POLICY=Never
                    if [ -f reports/docker-image.txt ]; then
                      REPO=$(cut -d: -f1 reports/docker-image.txt)
                      PULL_POLICY=IfNotPresent
                    fi
                    kubectl apply -f k8s/namespace.yaml
                    helm upgrade --install ${HELM_RELEASE} ./helm/deployguard \
                      -n ${HELM_NAMESPACE} --create-namespace \
                      --set image.repository="${REPO}" \
                      --set image.tag="${DOCKER_IMAGE_TAG}" \
                      --set image.pullPolicy="${PULL_POLICY}" \
                      --set replicaCount=1 \
                      --wait --timeout 5m
                '''
            }
        }

        stage('Selenium (Maven)') {
            when { expression { return sh(script: 'command -v mvn', returnStatus: true) == 0 } }
            steps {
                script {
                    def targetUrl = COMPOSE_URL
                    if (sh(script: 'command -v kubectl', returnStatus: true) == 0) {
                        targetUrl = K8S_NODEPORT_URL
                    }
                    dir('selenium-tests') {
                        sh "mvn -B -Dtest.baseUrl=${targetUrl} test"
                    }
                }
            }
        }

        stage('Verify deployment') {
            steps {
                sh '''
                    set -e
                    chmod +x scripts/wait-for-health.sh
                    if command -v kubectl >/dev/null 2>&1; then
                      scripts/wait-for-health.sh "${K8S_NODEPORT_URL}"
                    else
                      docker compose up -d --build --wait
                      scripts/wait-for-health.sh "${COMPOSE_URL}"
                      docker compose down -v
                    fi
                '''
            }
        }

        stage('Slack notify') {
            when { expression { return env.SLACK_WEBHOOK_URL != null } }
            steps {
                sh '''
                    set -e
                    curl -fsS -X POST -H "Content-type: application/json" \
                      --data "{\"text\":\"DeployGuard #${BUILD_NUMBER} succeeded: ${BUILD_URL}\"}" \
                      "${SLACK_WEBHOOK_URL}"
                '''
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
        }
        failure {
            script {
                if (env.SLACK_WEBHOOK_URL) {
                    sh '''
                        curl -fsS -X POST -H "Content-type: application/json" \
                          --data "{\"text\":\"DeployGuard #${BUILD_NUMBER} FAILED: ${BUILD_URL}\"}" \
                          "${SLACK_WEBHOOK_URL}" || true
                    '''
                }
            }
        }
    }
}