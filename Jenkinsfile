pipeline {
    agent any

    stages {
        stage('env') {
            steps {
                withCredentials([
                    file(
                        credentialsId: 'yolo-lesson-env',
                        variable: 'ENV_FILE'
                    )
                ]) {
                    sh '''
                        set -eu

                        cp "$ENV_FILE" .env

                        # Windows CRLF 및 줄 끝 공백 제거
                        sed -i 's/\\r$//; s/[[:blank:]]*$//' .env

                        chmod 600 .env
                    '''
                }
            }
        }

        stage('model') {
            steps {
                sh '''
                    set -eu

                    # 환경 변수 로딩
                    set -a
                    . ./.env
                    set +a

                    # S3 변수 뒤에 남아 있는 공백 제거
                    BUCKET=$(printf '%s' "$BUCKET" | sed 's/[[:space:]]*$//')
                    MODEL_KEY=$(printf '%s' "$MODEL_KEY" | sed 's/[[:space:]]*$//')

                    # 모델 저장 폴더 생성
                    mkdir -p "$(dirname "$HOST_MODEL_PATH")"

                    # S3에서 학습 모델 다운로드
                    aws s3 cp "s3://${BUCKET}/${MODEL_KEY}" \
                        "$HOST_MODEL_PATH" \
                        --region "$AWS_REGION"

                    # 다운로드된 모델 확인
                    test -s "$HOST_MODEL_PATH"

                    echo "Model download completed"
                    ls -lh "$HOST_MODEL_PATH"
                '''
            }
        }

        stage('up') {
            steps {
                sh '''
                    set -eu

                    # Docker 이미지 빌드 및 컨테이너 실행
                    docker compose up -d --build

                    # 컨테이너 실행 상태 확인
                    docker compose ps
                '''
            }
        }
    }

    post {
        success {
            echo 'Deployment successful'
        }

        failure {
            echo 'Deployment failed. Check console logs.'
        }
    }
}