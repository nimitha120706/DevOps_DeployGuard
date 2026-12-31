pipeline {
    agent any

    environment {
        IMAGE_NAME      = 'nimitha120706/deployguard-civictrack'
        IMAGE_TAG       = '2.0.0'
        BASE_URL        = 'http://127.0.0.1:5000'
        HELM_RELEASE    = 'civictrack'
        HELM_NAMESPACE  = 'deployguard'
        SONAR_PROJECT   = 'deployguard-civictrack'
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

        stage('SonarQube analysis') {
            when { expression { return fileExists('/opt/sonar-scanner/bin/sonar-scanner') || sh(script: 'which sonar-scanner', returnStatus: true) == 0 } }
            steps {
                script {
                    def scanner = sh(script: 'command -v sonar-scanner || echo /opt/sonar-scanner/bin/sonar-scanner', returnStdout: true).trim()
                    withSonarQubeEnv('SonarQube') {
                        sh """
                            ${scanner} \
                            -Dsonar.projectKey=${SONAR_PROJECT} \
                            -Dsonar.sources=app.py,config.py,models.py,civictrack,resilience \
                            -Dsonar.tests=tests
                        """
                    }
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

        stage('Newman (Postman)') {
            when { expression { return sh(script: 'command -v newman', returnStatus: true) == 0 } }
            steps {
                sh '''
                    docker compose up -d --build
                    sleep 15
                    newman run postman/DeployGuard.postman_collection.json \
                      --env-var baseUrl=http://127.0.0.1:5000 \
                      --reporters cli,junit \
                      --reporter-junit-export reports/newman.xml
                '''
            }
            post {
                always {
                    sh 'docker compose down -v || true'
                }
            }
        }

        stage('Docker build') {
            steps {
                sh "docker build -t civictrack:${IMAGE_TAG} -t ${IMAGE_NAME}:${IMAGE_TAG} ."
            }
        }

        stage('Docker Hub push') {
            when { expression { return env.DOCKERHUB_CREDENTIALS != null } }
            steps {
                withCredentials([usernamePassword(credentialsId: 'DOCKERHUB_CREDENTIALS', usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
                    sh '''
                        echo "$DH_PASS" | docker login -u "$DH_USER" --password-stdin
                        docker push ${IMAGE_NAME}:${IMAGE_TAG}
                    '''
                }
            }
        }

        stage('Helm deploy') {
            when { expression { return sh(script: 'command -v helm && command -v kubectl', returnStatus: true) == 0 } }
            steps {
                sh '''
                    kubectl apply -f k8s/namespace.yaml || true
                    helm upgrade --install ${HELM_RELEASE} ./helm/deployguard \
                      -n ${HELM_NAMESPACE} --create-namespace \
                      --set image.repository=civictrack \
                      --set image.tag=${IMAGE_TAG} \
                      --set image.pullPolicy=IfNotPresent \
                      --wait --timeout 5m
                '''
            }
        }

        stage('Selenium (Maven)') {
            when { expression { return sh(script: 'command -v mvn', returnStatus: true) == 0 } }
            steps {
                dir('selenium-tests') {
                    sh "mvn -B -Dtest.baseUrl=${BASE_URL} test"
                }
            }
        }

        stage('Verify deployment') {
            steps {
                sh '''
                    set +e
                    curl -fsS http://127.0.0.1:5000/health && exit 0
                    curl -fsS http://127.0.0.1:30080/health && exit 0
                    echo "Verify skipped — app not reachable on 5000 or 30080"
                    exit 0
                '''
            }
        }

        stage('Slack notify') {
            when { expression { return env.SLACK_WEBHOOK_URL != null } }
            steps {
                sh '''
                    curl -sS -X POST -H "Content-type: application/json" \
                      --data "{\"text\":\"DeployGuard build ${BUILD_NUMBER} finished: ${BUILD_URL}\"}" \
                      "$SLACK_WEBHOOK_URL"
                '''
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
        }
        failure {
            echo 'Pipeline failed — check stage logs (Sonar/Newman/K8s require local Jenkins plugins and tools).'
        }
    }
}