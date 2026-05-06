# gcp-web-app

## ローカルサーバ起動前に設定すること

IAM認証の設定を行う必要がある。
認証パターンは2つある。1つはgcloudで事前にログインし、プログラムでtokenを発行する方法
もしくは、SAアカウントの永続tokenを発行し、それをプログラムに張り付ける方法

### ADCマウント(ログイン済ユーザとして認証する)場合

1. ローカルでログイン

```bash
gcloud auth application-default login
```

2. コンテナ起動時にマウント

```bash
docker run \
  -v ~/.config/gcloud:/root/.config/gcloud \
  -p 8080:8080 \
  your-image
```

### SAキーを発行する場合

※googleが自動で作成するSAはユーザ利用を想定しておらず、この方法は使えない。必ず自動作成以外のSAを利用する必要がある

1. SAキー作成

```bash
gcloud iam service-accounts create (sa名)) \
  --display-name="client for local test"
```

2. SAに権限付与

```bash
gcloud run services add-iam-policy-binding my-service \
  --member=serviceAccount:(sa名))@(pjのID)).iam.gserviceaccount.com \
  --role=roles/run.invoker
```

例

```bash
gcloud run services add-iam-policy-binding transfer-data \
  --member=serviceAccount:(sa名))@((pjのID))).iam.gserviceaccount.com \
  --role=roles/run.invoker \
  --region=europe-west1
```

3. SAのキーを作る

```bash
gcloud iam service-accounts keys create key.json \
  --iam-account=(sa名))@(PJのID).iam.gserviceaccount.com
```

例

```bash
gcloud iam service-accounts keys create key.json \
  --iam-account=hugahuga@hogehoge.iam.gserviceaccount.com
created key [xxx] of type [json] as [key.json] for [hogehge@hugahuga.iam.gserviceaccount.com]
```

2. コンテナに渡す

```py
headers = {
  "Authorization": f"Bearer {token}"
}
```

### Workload Identity Federationを利用する方法

(本当はこれがいいらしい)
