
pipeline {
    agent any

    parameters {
        booleanParam(
            name: 'PUSH_TO_DOCKERHUB',
            defaultValue: false,
            description: 'Push the Docker image to Docker Hub. Requires DOCKERHUB_CREDENTIALS.'
        )

        booleanParam(
            name: 'RUN_SONAR',
            defaultValue: false,
            description: 'Run SonarQube analysis. Requires configured SonarQube server and scanner.'
        )

        booleanParam(
            name: 'DEPLOY_KUBERNETES',
            defaultValue: false,
            description: 'Deploy using Helm. Requires Kubernetes, kubectl and Helm.'
        )

        booleanParam(
            name: 'DEPLOY_HA_PROFILE',
            defaultValue: false,
            description: 'Use PostgreSQL and 2 replicas instead of SQLite.'
        )

        booleanParam(
            name: 'RUN_SELENIUM',
            defaultValue: false,
            description: 'Run Selenium login tests using Maven. Requires CIVICTRACK_DEMO_LOGIN credential.'
        )
    }

    environment {
        DOCKER_HUB_REPO = 'deployguard-civictrack'
        DOCKER_LOCAL_NAME = 'civictrack'
        DOCKER_IMAGE_TAG = "${BUILD_NUMBER}"

        HELM_RELEASE = 'civictrack'
        HELM_NAMESPACE = 'deployguard'

        SONAR_PROJECT = 'deployguard-civictrack'
        SONAR_SERVER_ID = 'SonarQube'

        COMPOSE_URL = 'http://127.0.0.1:5002'
        CIVICTRACK_PORT = '5002'
        K8S_NODEPORT_URL = 'http://127.0.0.1:30080'

        DEPLOY_IMAGE_REPO = 'civictrack'
    }

    options {
        timestamps()
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
    }

    stages {

        stage('Ensure Slack Channel') {
            steps {
                withCredentials([
                    string(
                        credentialsId: 'slack-token',
                        variable: 'SLACK_BOT_TOKEN'
                    )
                ]) {
                    bat '''
                        if not exist reports mkdir reports
                        curl.exe --fail --silent --show-error ^
                          --request POST https://slack.com/api/conversations.create ^
                          --header "Authorization: Bearer %SLACK_BOT_TOKEN%" ^
                          --header "Content-Type: application/json" ^
                          --data "{\"name\":\"deployguard\"}" ^
                          --output reports/slack-channel.json

                        powershell -NoProfile -Command ^
                          "$response = Get-Content reports/slack-channel.json -Raw | ConvertFrom-Json; ^
                           if (-not $response.ok -and $response.error -ne 'name_taken') { ^
                             throw ('Slack channel setup failed: ' + $response.error) ^
                           }"
                    '''
                }
            }
        }

        // Stage 1: Start notification
        stage('Start Notification') {
            steps {
                script {
                    try {
                        slackSend(
                            channel: 'deployguard',
                            color: '#439FE0',
                            message: "🚀 *STARTED:* DeployGuard 2.0 Job `${env.JOB_NAME}` [#${env.BUILD_NUMBER}] has started.\n<${env.BUILD_URL}|View Build>"
                        )
                    } catch (err) {
                        echo "Slack notification failed: ${err}"
                    }
                }
            }
        }

        // Stage 2: Checkout source code
        stage('Checkout') {
            steps {
                checkout scm
                echo 'Source code downloaded successfully.'
            }
        }

        // Stage 3: Python dependencies
        stage('Python Dependencies') {
            steps {
                bat '''
                    if not exist reports mkdir reports
                    python --version
                    python -m pip install -r requirements.txt
                '''
            }
        }

        // Stage 4: Python unit tests
        stage('pytest') {
            steps {
                bat '''
                    python -m pytest tests/ -v --junitxml=reports/junit-pytest.xml
                '''
            }
        }

        // Stage 5: Docker image build
        stage('Docker Build') {
            steps {
                bat '''
                    docker --version
                    docker build -t %DOCKER_LOCAL_NAME%:%DOCKER_IMAGE_TAG% -t %DOCKER_LOCAL_NAME%:latest .
                '''
            }
        }

        // Stage 6: Docker Compose and Newman API tests
        stage('Compose Up & Newman') {
            steps {
                bat '''
                    docker compose version >nul 2>&1
                    if errorlevel 1 (
                        docker-compose up -d --build
                    ) else (
                        docker compose up -d --build --wait
                    )

                    curl.exe --fail --retry 30 --retry-connrefused --retry-delay 2 %COMPOSE_URL%/

                    where newman >nul 2>&1
                    if errorlevel 1 (
                        call npm install -g newman
                    )
                    call npx --yes newman run postman/DeployGuard.postman_collection.json ^
                      --env-var baseUrl=%COMPOSE_URL% ^
                      --reporters cli ^
                      --bail

                    curl.exe --fail --request DELETE %COMPOSE_URL%/simulate-failure
                '''
            }
        }

        // Stage 7: SonarQube
        stage('SonarQube Analysis & Quality Gate') {
            when {
                expression {
                    return params.RUN_SONAR
                }
            }

            steps {
                script {
                    withSonarQubeEnv("${SONAR_SERVER_ID}") {
                        bat '''
                            sonar-scanner.bat ^
                              -Dproject.settings=sonar-project.properties ^
                              -Dsonar.projectKey=%SONAR_PROJECT%
                        '''
                    }

                    timeout(time: 5, unit: 'MINUTES') {
                        waitForQualityGate abortPipeline: true
                    }
                }
            }
        }

        // Stage 8: Docker Hub push
        stage('Docker Hub Push') {
            when {
                expression {
                    return params.PUSH_TO_DOCKERHUB
                }
            }

            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'DOCKERHUB_CREDENTIALS',
                        usernameVariable: 'DH_USER',
                        passwordVariable: 'DH_PASS'
                    )
                ]) {
                    bat '''
                        @echo off
                        echo %DH_PASS% | docker login -u %DH_USER% --password-stdin

                        docker tag %DOCKER_LOCAL_NAME%:%DOCKER_IMAGE_TAG% %DH_USER%/%DOCKER_HUB_REPO%:%DOCKER_IMAGE_TAG%

                        docker push %DH_USER%/%DOCKER_HUB_REPO%:%DOCKER_IMAGE_TAG%

                        echo %DH_USER%/%DOCKER_HUB_REPO% > reports/docker-image-repo.txt
                    '''
                }

                script {
                    env.DEPLOY_IMAGE_REPO = readFile(
                        'reports/docker-image-repo.txt'
                    ).trim()
                }
            }
        }

        // Stage 9: Kubernetes and Helm deployment
        stage('Helm Deploy') {
            when {
                expression {
                    return params.DEPLOY_KUBERNETES
                }
            }

            steps {
                bat '''
                    kubectl apply -f k8s/namespace.yaml
                '''

                script {
                    def valuesArgument = params.DEPLOY_HA_PROFILE
                        ? '-f helm/deployguard/values-ha.yaml'
                        : '--set replicaCount=1'

                    def pullPolicy = params.PUSH_TO_DOCKERHUB
                        ? 'IfNotPresent'
                        : 'Never'

                    bat """
                        helm upgrade --install %HELM_RELEASE% helm/deployguard ^
                          -n %HELM_NAMESPACE% --create-namespace ^
                          ${valuesArgument} ^
                          --set image.repository=${env.DEPLOY_IMAGE_REPO} ^
                          --set image.tag=%DOCKER_IMAGE_TAG% ^
                          --set image.pullPolicy=${pullPolicy} ^
                          --wait --timeout 5m
                    """
                }
            }
        }

        // Stage 10: Selenium login automation
        stage('Selenium (Maven)') {
            when {
                expression {
                    return params.RUN_SELENIUM
                }
            }

            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'CIVICTRACK_DEMO_LOGIN',
                        usernameVariable: 'TEST_LOGIN_USER',
                        passwordVariable: 'TEST_LOGIN_PASSWORD'
                    )
                ]) {
                    bat '''
                        cd selenium-tests

                        mvn -B ^
                          -Dtest.baseUrl=%COMPOSE_URL% ^
                          -Dtest.login.user=%TEST_LOGIN_USER% ^
                          -Dtest.login.password=%TEST_LOGIN_PASSWORD% ^
                          test
                    '''
                }
            }
        }

        // Stage 11: Deployment verification
        stage('Verify Deployment') {
            steps {
                bat '''
                    curl.exe --fail --retry 10 --retry-connrefused --retry-delay 2 %COMPOSE_URL%/

                    echo Deployment verification successful.
                    echo VERIFY_OK=%COMPOSE_URL% > reports/verify-url.txt
                '''
            }
        }
    }

    post {

        always {
            script {
                junit(
                    testResults: 'reports/*.xml',
                    allowEmptyResults: true
                )

                archiveArtifacts(
                    artifacts: 'reports/**',
                    allowEmptyArchive: true
                )

                // Stop test containers without deleting their volumes.
                bat(
                    returnStatus: true,
                    script: '''
                        docker compose version >nul 2>&1
                        if errorlevel 1 (
                            docker-compose down
                        ) else (
                            docker compose down
                        )
                    '''
                )
            }
        }

        success {
            script {
                try {
                    slackSend(
                        channel: 'deployguard',
                        color: 'good',
                        message: "✅ *SUCCESS:* DeployGuard 2.0 Job `${env.JOB_NAME}` [#${env.BUILD_NUMBER}] completed successfully.\n<${env.BUILD_URL}|View Build>"
                    )
                } catch (err) {
                    echo "Slack notification failed: ${err}"
                }
            }
        }

        failure {
            script {
                try {
                    slackSend(
                        channel: 'deployguard',
                        color: 'danger',
                        message: "❌ *FAILURE:* DeployGuard 2.0 Job `${env.JOB_NAME}` [#${env.BUILD_NUMBER}] failed.\n<${env.BUILD_URL}console|View Console Logs>"
                    )
                } catch (err) {
                    echo "Slack notification failed: ${err}"
                }
            }
        }

        unstable {
            script {
                try {
                    slackSend(
                        channel: 'C0D1CTAV0SW',
                        color: 'warning',
                        message: "⚠️ *UNSTABLE:* DeployGuard 2.0 Job `${env.JOB_NAME}` [#${env.BUILD_NUMBER}] finished with warnings or test failures.\n<${env.BUILD_URL}|View Build>"
                    )
                } catch (err) {
                    echo "Slack notification failed: ${err}"
                }
            }
        }
    }
}
