# Збирає заготовки/broken: python поломки.py ../заготовки/broken
import sys,os
T='''# Поломка {n}. Уся система в одному файлі, свій простір імен broken-{n}, вхід http://localhost:509{n}
# Паролі навчальні й записані просто тут: це поломка не з тих, які треба шукати.
apiVersion: v1
kind: Namespace
metadata: {{ name: broken-{n} }}
---
apiVersion: v1
kind: Secret
metadata: {{ name: shop-secret, namespace: broken-{n} }}
stringData:
  DB_PASSWORD: try-only
  JWT_KEY: try-only-try-only-try-only-try-only-2026
  BANK_CALLBACK_KEY: try-bank
---
apiVersion: v1
kind: Service
metadata: {{ name: db, namespace: broken-{n} }}
spec:
  clusterIP: None
  selector: {{ app: db }}
  ports: [{{ port: 5432 }}]
---
apiVersion: apps/v1
kind: StatefulSet
metadata: {{ name: db, namespace: broken-{n} }}
spec:
  serviceName: db
  replicas: 1
  selector: {{ matchLabels: {{ app: db }} }}
  template:
    metadata: {{ labels: {{ app: db, system: shop }} }}
    spec:
      containers:
        - name: postgres
          image: postgres:18-alpine
          ports: [{{ containerPort: 5432 }}]
          env:
            - {{ name: POSTGRES_DB, value: shop }}
            - {{ name: POSTGRES_USER, value: shop }}
            - {{ name: POSTGRES_PASSWORD, valueFrom: {{ secretKeyRef: {{ name: shop-secret, key: DB_PASSWORD }} }} }}
          volumeMounts: [{{ name: data, mountPath: /var/lib/postgresql }}]
          readinessProbe:
            exec: {{ command: [pg_isready, -h, 127.0.0.1, -U, shop, -d, shop] }}
            periodSeconds: 3
          resources: {{ requests: {{ cpu: 50m, memory: 128Mi }}, limits: {{ memory: 512Mi }} }}
  volumeClaimTemplates:
    - metadata: {{ name: data }}
      spec:
        accessModes: [ReadWriteOnce]
{sc}        resources: {{ requests: {{ storage: 1Gi }} }}
---
apiVersion: v1
kind: Service
metadata: {{ name: api, namespace: broken-{n} }}
spec:
  type: NodePort
  selector: {{ {sel} }}
  ports: [{{ port: 80, targetPort: 8080, nodePort: 3009{n} }}]
---
apiVersion: apps/v1
kind: Deployment
metadata: {{ name: api, namespace: broken-{n} }}
spec:
  replicas: 2
  selector: {{ matchLabels: {{ app: api }} }}
  template:
    metadata: {{ labels: {{ app: api, system: shop }} }}
    spec:
      initContainers:               # чекає, доки база відповість; лише тоді стартує api
        - name: wait-db
          image: postgres:18-alpine
          command: [sh, -c, "until pg_isready -h db -U shop; do sleep 1; done"]
      containers:
        - name: api
          image: shop-api:1.0
          ports: [{{ containerPort: 8080 }}]
          env:
            - {{ name: Database__Provider, value: Postgres }}
            - {{ name: DB_PASSWORD, valueFrom: {{ secretKeyRef: {{ name: shop-secret, key: DB_PASSWORD }} }} }}
            - {{ name: Database__ConnectionString, value: Host=db;Database=shop;Username=shop;Password=$(DB_PASSWORD) }}
            - {{ name: Jwt__Key, valueFrom: {{ secretKeyRef: {{ name: shop-secret, key: JWT_KEY }} }} }}
            - {{ name: Bank__CallbackKey, valueFrom: {{ secretKeyRef: {{ name: shop-secret, key: BANK_CALLBACK_KEY }} }} }}
          startupProbe: {{ httpGet: {{ path: /health/live, port: 8080 }}, periodSeconds: 2, failureThreshold: 30 }}
          readinessProbe: {{ httpGet: {{ path: /health/ready, port: 8080 }}, periodSeconds: 3, timeoutSeconds: 2 }}
          livenessProbe: {{ httpGet: {{ path: {live}, port: 8080 }}, periodSeconds: 10 }}
          resources: {{ requests: {{ cpu: 50m, memory: 128Mi }}, limits: {{ memory: 256Mi }} }}
'''
o=sys.argv[1]
for n,sc,sel,live in ((1,'        storageClassName: fast\n','app: api','/health/live'),(2,'','app: api','/healthz'),(3,'','system: shop','/health/live')):
    open(f'{o}/{n}/shop.yaml','w',encoding='utf-8').write(T.format(n=n,sc=sc,sel=sel,live=live))
