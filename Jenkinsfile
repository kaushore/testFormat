@Library('DI-DevOps-Configurations')

def config = appealsIngestionBe()

pipeline {
    agent {
        kubernetes {
            label 'aks-agent'
        }
    }

    parameters {
            string(name: 'GIT_COMMIT', defaultValue: '', description: 'Git commit SHA to build', trim: true)
        }

    options {
            disableConcurrentBuilds()
    }

    stages{
        
        stage('Set build variables'){
            steps {
                script {
                    env.REPO_NAME = config.REPO_NAME
                    env.REPO_URL = config.REPO_URL
                    env.VAULT_URL = config.VAULT_URL
                    env.SONARQUBE_URL = config.SONARQUBE_URL
                    env.DEV_BRANCH = config.DEV_BRANCH
                    env.INT_BRANCH = config.INT_BRANCH
                    env.PROD_BRANCH = config.PROD_BRANCH
                    env.IMAGE_NAME = config.IMAGE_NAME
                    env.ACR_REPO = config.ACR_REPO
                    env.GIT_SHA = "${GIT_COMMIT.take(10)}"
                    env.BRANCH = "${env.BRANCH_NAME ?: env.CHANGE_BRANCH ?: 'unknown'}"
                    env.IMAGE_TAG = "${env.BRANCH.replaceAll('/', '-')}-${env.BUILD_NUMBER}-${GIT_SHA}"
                    env.LATEST_IMAGE_TAG = "${env.BRANCH.replaceAll('/', '-')}"
                    env.DEPLOYMENT_NAME = config.DEPLOYMENT_NAME
                    env.CONTAINER_NAME = config.CONTAINER_NAME
                    env.GIT_CREDENTIALS_ID = config.GIT_CREDENTIALS_ID
                    env.SONAR_PROJECTNAME = config.SONAR_PROJECTNAME
                    env.SONAR_PROJECTKEY = config.SONAR_PROJECTKEY
                }
            }
        }
        
        stage('Checkout with GIT_COMMIT') {
            when {
                expression {
                    return params.GIT_COMMIT?.trim()
                }
            }
            steps {
                checkout([
                    $class: 'GitSCM',
                    branches: [[name: "*/${params.GIT_COMMIT}"]],
                    userRemoteConfigs: [[
                        url: "${config.REPO_URL}",
                        credentialsId: "${GIT_CREDENTIALS_ID}"
                    ]]
                ])
            }
        }

        stage('Default Checkout'){
            when {
                expression {
                    return !params.GIT_COMMIT?.trim()
                }
            }
            steps {
                checkout scm
            }
        }

        stage('Make entrypoint executable') {
            steps {
                script {
                    container('aks-agent') {
                        sh '''
                            chmod +x ./entrypoint.sh
                        '''
                    }
                }
            }
        }

        stage('Fetch from Vault and SonarQube Analysis') {
            steps {
                withVault(configuration: [
                    vaultCredentialId: 'vault-token',
                    vaultUrl: "${VAULT_URL}"
                ], vaultSecrets: [[
                    path: 'jenkinskv/SonarQube',
                    secretValues: [
                        [envVar: 'PROJECT_TOKEN', vaultKey: 'admin-token']
                    ]
                ]] ) {
                    withSonarQubeEnv('trulogik-sonarQube') {
                        container('aks-agent') {
                            sh """
                                sonar-scanner -Dsonar.projectName=${SONAR_PROJECTNAME} \
                                    -Dsonar.projectKey=${SONAR_PROJECTKEY} \
                                    -Dsonar.sources=. \
                                    -Dsonar.host.url=${SONARQUBE_URL} \
                                    -Dsonar.login=${PROJECT_TOKEN} \
                                    -Dsonar.projectVersion=${IMAGE_TAG} \
                                    -Dsonar.exclusions=**/tests/**,.dockerignore,**/Dockerfile,**/deployment-aks.yaml,**/requirements.txt
                            """
                        }
                    }
                }
            }
        }

        // stage('Quality Gate Check') {
        //     steps {
        //         script {
        //             timeout(time: 5, unit: 'MINUTES') {
        //                 waitForQualityGate abortPipeline: true
        //             }
        //         }
        //     }
        // }
 
        stage('Approval for deployment') {
            when {
                expression {
                    return (env.CHANGE_TARGET == null)
                }
            }
            steps {
                timeout(time: 15, unit: 'MINUTES') {
                    script {
                        APPROVED = input(
                            message: 'Approve deployment to Kubernetes Cluster?', 
                            parameters: [
                                choice(
                                    name: 'APPROVE', 
                                    choices: ['Yes', 'No'], 
                                    description: 'Select "Yes" to approve the deployment'
                                )
                            ]
                        )
                    }
                }
            }
        }

        stage('Build Docker Image') {
            when {
                expression {
                    return env.CHANGE_TARGET == env.INT_BRANCH || env.CHANGE_TARGET == env.PROD_BRANCH || APPROVED == 'Yes'
                }
            }
            steps {
                container('aks-agent') {
                    sh """
                        docker build -t ${ACR_REPO}/${IMAGE_NAME}:${IMAGE_TAG} .
                        docker tag ${ACR_REPO}/${IMAGE_NAME}:${IMAGE_TAG} ${ACR_REPO}/${IMAGE_NAME}:${LATEST_IMAGE_TAG}
                    """
                }
            }
        }

        stage('Push Docker Image to ACR') {
            when {
                expression {
                    return APPROVED == 'Yes'
                }
            }
            steps {
                withVault(configuration: [vaultCredentialId: 'vault-token', vaultUrl: VAULT_URL], vaultSecrets: [
                    [path: 'jenkinskv/python/acr', secretValues: [
                        [envVar: 'ACR_NAME', vaultKey: 'ACR_NAME'],
                        [envVar: 'ACR_USERNAME', vaultKey: 'ACR_USERNAME'],
                        [envVar: 'ACR_PASSWORD', vaultKey: 'ACR_PASSWORD']
                    ]]]
                ) {
                    container('aks-agent') {
                        sh """
                            echo "${ACR_PASSWORD}" | docker login ${ACR_REPO} -u ${ACR_USERNAME} --password-stdin
                            docker push ${ACR_REPO}/${IMAGE_NAME}:${IMAGE_TAG}
                            docker push ${ACR_REPO}/${IMAGE_NAME}:${LATEST_IMAGE_TAG}
                        """
                    }
                }
            }
        }

        stage('Deploy to Kubernetes Cluster') {
            when {
                expression {
                    return APPROVED == 'Yes'
                }
            }
            steps{
                container('aks-agent') {
                        AKSAppDeployment(
                        repoName: config.REPO_NAME,
                        branchName: env.BRANCH_NAME,
                        gitCredentialsId: config.GIT_CREDENTIALS_ID,
                        deploymentName: config.DEPLOYMENT_NAME,
                        containerName: config.CONTAINER_NAME,
                        imageName: config.ACR_REPO + '/' + config.IMAGE_NAME + ':' + env.IMAGE_TAG,
                        namespace: env.BRANCH_NAME == config.INT_BRANCH ? config.INT_NAMESAPCE : (env.BRANCH_NAME == config.PROD_BRANCH ? config.PROD_NAMESPACE : config.DEV_NAMESPACE)
                    )
                }
            }
        }
    }
 
    post {
        always {
            cleanWs()
        }
        success {
            echo 'Pipeline completed successfully!'
        }
        failure {
            echo 'Pipeline failed!'
        }
    }
}