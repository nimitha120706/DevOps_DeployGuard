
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
            defaultValue: true,
            description: 'Run Selenium login tests using Maven. Requires CIVICTRACK_DEMO_LOGIN credential.'
        )
    }

    environment {
        DOCKER_HUB_REPO = 'deployguard-civictrack'
        DOCKER_LOCAL_NAME = 'civictrack'
        DOCKER_IMAGE_TAG = "${BUILD_NUMBER}"

        HELM_RELEASE = 'civictrack'
        HELM_NAMESPACE = 'deployguard'

        SONAR_PROJECT = 'nimitha120706_DevOps_DeployGuard'
        SONAR_SERVER_ID = 'SonarCloud'

        COMPOSE_URL = 'http://127.0.0.1:5002'
        CIVICTRACK_PORT = '5002'
        K8S_NODEPORT_URL = 'http://127.0.0.1:30080'

        DEPLOY_IMAGE_REPO = 'civictrack'

        // Slack channel ID (Slack Notifications plugin + webhook override)
        SLACK_CHANNEL = 'C0D1CTAV0SW'

        // Windows paths as forward slashes (backslashes break Groovy Jenkinsfile parsing)
        KUBECONFIG_PATH = 'C:/Users/nimit/.kube/config'
        HELM_EXE = 'C:/Users/Public/helm.exe'
    }

    options {
        timestamps()
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
                script {
                    if (fileExists('ci/defaults.env')) {
                        readFile('ci/defaults.env').split('\n').each { line ->
                            def trimmed = line.trim()
                            if (trimmed && !trimmed.startsWith('#') && trimmed.contains('=')) {
                                def parts = trimmed.split('=', 2)
                                def key = parts[0].trim()
                                def val = parts[1].trim()
                                if (key == 'SLACK_CHANNEL') {
                                    env.SLACK_CHANNEL = val
                                }
                                if (key == 'SLACK_WEBHOOK_URL') {
                                    env.SLACK_WEBHOOK_URL = val
                                }
                            }
                        }
                    }
                    echo "Slack channel (from ci/defaults.env): ${env.SLACK_CHANNEL}"
                    def envCi = fileExists('ci/defaults.env') ? readFile('ci/defaults.env').trim() : ''
                    if (fileExists('ci/defaults.env.local')) {
                        envCi += '\n' + readFile('ci/defaults.env.local').trim()
                    }
                    if (envCi) {
                        writeFile file: '.env.ci', text: envCi + '\n'
                    }
                }
            }
        }

        stage('Start Notification') {
            steps {
                script {
                    def msg = "🚀 *STARTED:* DeployGuard 2.0 Job `${env.JOB_NAME}` [#${env.BUILD_NUMBER}] has started.\n<${env.BUILD_URL}|View Build>"
                    writeFile file: 'reports/slack-body.txt', text: msg
                    catchError(buildResult: null, stageResult: null) {
                       withCredentials([string(credentialsId: 'SLACK_WEBHOOK_URL', variable: 'SLACK_WEBHOOK_URL')]) {
    bat 'python scripts/slack-post.py #439FE0 @reports/slack-body.txt'
}
                    }
                }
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
                script {
                    if (fileExists('ci/defaults.env')) {
                        writeFile file: '.env.ci', text: readFile('ci/defaults.env')
                    }
                }
                bat '''
                    docker-compose --env-file .env.ci -f docker-compose.yml -f docker-compose.jenkins.yml down
                    docker-compose --env-file .env.ci -f docker-compose.yml -f docker-compose.jenkins.yml up -d --build
                    curl.exe --fail --retry 30 --retry-connrefused --retry-delay 2 %COMPOSE_URL%/health

                    curl.exe --fail --retry 30 --retry-connrefused --retry-delay 2 %COMPOSE_URL%/health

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
                catchError(buildResult: 'SUCCESS', stageResult: 'FAILURE') {
                    script {
                        withSonarQubeEnv("${SONAR_SERVER_ID}") {
                            def sonarScanner = tool 'SonarScanner'
                            bat """
                                "${sonarScanner}\\bin\\sonar-scanner.bat" ^
                                  -Dproject.settings=sonar-project.properties ^
                                  -Dsonar.projectKey=%SONAR_PROJECT%
                            """
                        }

                        timeout(time: 5, unit: 'MINUTES') {
                            waitForQualityGate abortPipeline: true
                        }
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
                catchError(buildResult: 'SUCCESS', stageResult: 'FAILURE') {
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
                    kubectl --kubeconfig=%KUBECONFIG_PATH% apply -f k8s/namespace.yaml
                '''

                script {
                    def valuesArgument = params.DEPLOY_HA_PROFILE
                        ? '-f helm/deployguard/values-ha.yaml'
                        : '--set replicaCount=1'

                    def pullPolicy = params.PUSH_TO_DOCKERHUB
                        ? 'IfNotPresent'
                        : 'Never'

                    bat """
                        "%HELM_EXE%" upgrade --install %HELM_RELEASE% helm/deployguard ^
                          --kubeconfig %KUBECONFIG_PATH% ^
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
                catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE') {
                    bat '''
                        docker-compose --env-file .env.ci -f docker-compose.yml -f docker-compose.jenkins.yml up -d
                        curl.exe --fail --retry 20 --retry-delay 2 %COMPOSE_URL%/health
                    '''
                    script {
                        def mvnBat = '''
                            cd selenium-tests
                            C:/Maven/apache-maven-3.10.0/bin/mvn.cmd -B ^
                              -Dtest.baseUrl=%COMPOSE_URL% ^
                              -Dtest.login.user=%TEST_LOGIN_USER% ^
                              -Dtest.login.password=%TEST_LOGIN_PASSWORD% ^
                              test
                        '''
                        try {
                            withCredentials([
                                usernamePassword(
                                    credentialsId: 'CIVICTRACK_DEMO_LOGIN',
                                    usernameVariable: 'TEST_LOGIN_USER',
                                    passwordVariable: 'TEST_LOGIN_PASSWORD'
                                )
                            ]) { bat mvnBat }
                        } catch (err) {
                            echo "CIVICTRACK_DEMO_LOGIN not set — using demo defaults from .env.example"
                            bat '''
                                cd selenium-tests
                                C:/Maven/apache-maven-3.10.0/bin/mvn.cmd -B ^
                                  -Dtest.baseUrl=%COMPOSE_URL% ^
                                  -Dtest.login.user=civictrack-demo ^
                                  -Dtest.login.password=DeployGuard@2025 ^
                                  test
                            '''
                        }
                    }
                }
            }
        }

        // Stage 11: Deployment verification
        stage('Verify Deployment') {
            steps {
                bat '''
                    curl.exe --fail --retry 10 --retry-connrefused --retry-delay 2 %COMPOSE_URL%/health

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

            bat(
                returnStatus: true,
                script: '''
                    docker-compose --env-file .env.ci -f docker-compose.yml -f docker-compose.jenkins.yml down
                '''
            )
        }
    }

    success {
        script {
            def msg = "SUCCESS: DeployGuard 2.0 Job `${env.JOB_NAME}` [#${env.BUILD_NUMBER}] completed successfully.\n<${env.BUILD_URL}|View Build>"
            writeFile file: 'reports/slack-body.txt', text: msg

            catchError(buildResult: null, stageResult: null) {
                withCredentials([string(credentialsId: 'SLACK_WEBHOOK_URL', variable: 'SLACK_WEBHOOK_URL')]) {
                    bat 'python scripts/slack-post.py good @reports/slack-body.txt'
                }
            }
        }
    }

    failure {
        script {
            def msg = "FAILURE: DeployGuard 2.0 Job `${env.JOB_NAME}` [#${env.BUILD_NUMBER}] failed.\n<${env.BUILD_URL}console|View Console Logs>"
            writeFile file: 'reports/slack-body.txt', text: msg

            catchError(buildResult: null, stageResult: null) {
                withCredentials([string(credentialsId: 'SLACK_WEBHOOK_URL', variable: 'SLACK_WEBHOOK_URL')]) {
                    bat 'python scripts/slack-post.py danger @reports/slack-body.txt'
                }
            }
        }
    }

    unstable {
        script {
            def msg = "UNSTABLE: DeployGuard 2.0 Job `${env.JOB_NAME}` [#${env.BUILD_NUMBER}] finished with warnings or test failures.\n<${env.BUILD_URL}|View Build>"
            writeFile file: 'reports/slack-body.txt', text: msg

            catchError(buildResult: null, stageResult: null) {
                withCredentials([string(credentialsId: 'SLACK_WEBHOOK_URL', variable: 'SLACK_WEBHOOK_URL')]) {
                    bat 'python scripts/slack-post.py warning @reports/slack-body.txt'
                }
            }
        }
    }
}
}

    
