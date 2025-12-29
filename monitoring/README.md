# Monitoramento com Prometheus e Grafana

Este projeto está configurado com observabilidade completa usando Prometheus e Grafana.

## Estrutura

```
monitoring/
├── prometheus/
│   └── prometheus.yml          # Configuração do Prometheus
└── grafana/
    └── provisioning/
        ├── datasources/
        │   └── prometheus.yml   # Datasource automático do Prometheus
        └── dashboards/
            └── dashboard.yml    # Configuração de dashboards
```

## Como usar

### 1. Iniciar todos os serviços

```bash
docker-compose up -d --build
```

Isso iniciará:
- **Aplicação FastAPI**: `http://localhost:8000`
- **Prometheus**: `http://localhost:9090`
- **Grafana**: `http://localhost:3000`

### 2. Acessar o Grafana

- **URL**: http://localhost:3000
- **Usuário**: `admin`
- **Senha**: `admin` (altere após o primeiro login)

### 3. Métricas disponíveis

A aplicação FastAPI expõe métricas automaticamente em:
- **Endpoint de métricas**: `http://localhost:8000/metrics`

O Prometheus coleta essas métricas automaticamente a cada 15 segundos.

### 4. Métricas coletadas

O `prometheus-fastapi-instrumentator` coleta automaticamente:

- **http_requests_total**: Total de requisições HTTP
- **http_request_duration_seconds**: Duração das requisições
- **http_request_size_bytes**: Tamanho das requisições
- **http_response_size_bytes**: Tamanho das respostas
- **http_requests_in_progress**: Requisições em progresso

### 5. Dashboard pré-configurado

Um dashboard completo já está configurado e será carregado automaticamente no Grafana:

- **Nome**: "LSTM API - Dashboard de Monitoramento"
- **Painéis incluídos**:
  - Taxa de Requisições por Segundo
  - Requisições em Progresso
  - Latência das Requisições (P50, P95, P99)
  - Requisições por Status Code (gráfico de pizza)
  - Requisições por Endpoint
  - Tamanho Médio de Requisições e Respostas
  - Taxa de Sucesso (2xx)

O dashboard é atualizado automaticamente a cada 10 segundos e mostra dados das últimas 15 minutos.

### 6. Criar dashboards personalizados

Se quiser criar dashboards adicionais:

1. Acesse o Grafana em http://localhost:3000
2. Faça login com as credenciais padrão
3. Vá em **Dashboards** > **New Dashboard**
4. Adicione painéis usando queries Prometheus como:
   - `rate(http_requests_total[5m])` - Taxa de requisições
   - `histogram_quantile(0.95, http_request_duration_seconds_bucket)` - P95 de latência
   - `sum(http_requests_total) by (status)` - Requisições por status

### 7. Verificar métricas no Prometheus

Acesse http://localhost:9090 e use a interface de query do Prometheus para explorar as métricas.

## Configuração

### Prometheus

O arquivo `prometheus/prometheus.yml` configura:
- Intervalo de coleta: 15 segundos
- Retenção de dados: 200 horas
- Target: `app:8000` (aplicação FastAPI)

### Grafana

O datasource do Prometheus é configurado automaticamente via provisioning em `grafana/provisioning/datasources/prometheus.yml`.

## Troubleshooting

- Se as métricas não aparecerem, verifique se o serviço `app` está rodando e acessível
- Verifique os logs: `docker-compose logs app`
- Teste o endpoint de métricas: `curl http://localhost:8000/metrics`
- Verifique se o Prometheus está coletando: http://localhost:9090/targets

