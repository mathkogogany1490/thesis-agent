pipeline {
    agent any
    stages {
        stage('env') {
            steps {
                withCredentials([file(credentialsId: 'yolo-lesson-env', variable: 'ENV_FILE')]) {
                    sh '''
                      set -eu
                      cp "$ENV_FILE" .env
                      chmod 600 .env
                    '''
                }
            }
        }
        stage('model') {
            steps {
                sh '''
                  set -eu
                  set -a
                  . ./.env
                  set +a
                  mkdir -p "$(dirname "$HOST_MODEL_PATH")"
                  aws s3 cp "s3://${BUCKET}/${MODEL_KEY}" "$HOST_MODEL_PATH" --region "$AWS_REGION"
                '''
            }
        }
        stage('up') {
            steps {
                sh '''
                  set -eu
                  docker compose up -d --build
                '''
            }
        }
    }
}