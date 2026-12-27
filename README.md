# Travel Multi-Agent: AI Testing & LLM Evaluation Framework

A practical project focused on **AI Testing, Test Automation, and LLM Evaluation** for multi-agent AI systems.

The project uses a five-agent travel planning workflow as its **System Under Test (SUT)**. The primary objective is not only to build an agent-based application, but to evaluate its reliability, validate agent responsibilities, detect hallucinations, and measure the quality of AI-generated outputs.

The project brings together traditional software testing practices and modern LLM evaluation techniques.

## Project Overview

The system generates travel plans by coordinating specialized AI agents. Each agent has a defined responsibility, and the Supervisor manages the overall workflow.

The project focuses on validating:

- Agent routing and responsibility boundaries
- Data consistency between agents
- Structured output and ID preservation
- Factuality and groundedness
- Hallucination detection
- LLM-as-a-Judge reliability
- Workflow execution and performance

## System Architecture

The System Under Test consists of five agents:

| Agent | Responsibility |
|---|---|
| Supervisor Agent | Analyzes requests and coordinates agent execution |
| Travel Research Agent | Researches tourist attractions and destinations |
| Restaurant Agent | Researches restaurants and local dishes |
| Itinerary Agent | Creates travel itineraries using research results |
| Review Agent | Reviews the generated itinerary against available research data |

### Workflow Orchestration

The Supervisor dynamically routes user requests to the relevant specialist agents.

For a complete travel planning request:

1. Travel Research and Restaurant Research can run in parallel.
2. The Itinerary Agent uses the collected research data.
3. The Review Agent validates the generated itinerary.

The Itinerary and Review agents do not perform independent web research. Their outputs must be based on the supplied data.

## Testing & Evaluation Strategy

The main focus of this project is testing the behavior and quality of the multi-agent workflow.

| Testing Layer | Scope | Status |
|---|---|---|
| Unit Testing | Settings, Langflow client and Langfuse Reader | Implemented |
| Integration Testing | Python client and Langflow API | Implemented |
| Agent Routing Testing | Expected, missing and duplicate agent invocation checks | Implemented |
| Agent Responsibility Testing | Agent scope and responsibility boundaries | In progress |
| Data Contract Testing | Structured data and ID preservation | In progress |
| LLM Evaluation | Factuality, groundedness and hallucinations | In progress |
| End-to-End Testing | Complete multi-agent workflow | In progress |
| Regression Testing | Golden Dataset-based evaluation | Planned |

### Python Test Automation

Python-based automated tests are implemented using Pytest.

Current unit test coverage includes:

- Environment configuration validation
- Required configuration values
- Timeout validation
- Langflow client initialization
- HTTP request handling
- Connection and timeout errors
- Invalid JSON response handling
- Langfuse observation retrieval
- Cursor-based pagination
- Agent observation filtering and chronological sorting

**Run unit tests:**

```bash
uv run pytest tests/unit -v
```

**Run live Langflow integration tests (PowerShell):**

```powershell
$env:RUN_LANGFLOW_INTEGRATION_TESTS="true"
uv run pytest tests/integration -v
```

Integration tests are opt-in and require a running Langflow instance with valid configuration.

### Agent Routing Testing

Agent routing is tested through live integration tests using Pytest, the Langflow API and Langfuse observations.

The tests verify whether the Supervisor invokes the expected specialist agents for each request.

The current integration test suite covers four scenarios:

| Scenario | Expected Agent Invocations |
|---|---|
| Travel Only | `travel_research` |
| Restaurant Only | `restaurant_research` |
| Planning + Review | `travel_research`, `itinerary_planning`, `review_validation` |
| Full Workflow | `travel_research`, `restaurant_research`, `itinerary_planning`, `review_validation` |

The routing checks validate:

- Expected agent invocations
- Missing mandatory agent invocations
- Duplicate agent invocations

**Run Agent Routing integration tests:**

```powershell
$env:RUN_LANGFLOW_INTEGRATION_TESTS="true"
uv run pytest tests/integration/test_langflow_api.py -v -s
```

**Latest test execution:**

- Date: December 27, 2026
- Scenarios executed: 4
- Passed: 4
- Failed: 0
- Execution time: 295.57 seconds

All four routing integration scenarios passed.

### Running Langflow Locally

The multi-agent workflow is orchestrated using Langflow.

**Start Langflow (PowerShell):**

```powershell
.\.venv-langflow\Scripts\langflow.exe run --env-file .\.env
```

Once Langflow has started, open the local interface:

http://localhost:7860

**Environment:**

- Python: 3.12.16
- Langflow: 1.14.0
- Virtual environment: `.venv-langflow`
- Configuration: Project-root `.env` file

The `.env` file contains local configuration and API credentials. It must not be committed to version control.

### Agent Testing & Data Contract Validation

Each agent has a clearly defined scope. Testing aims to verify that agents follow their responsibilities and do not perform tasks outside their assigned roles.

Key validation areas:

- Correct agent routing
- Agent scope restrictions
- Research execution and handoff
- Structured output consistency
- Data Contract compliance
- Preservation of entity IDs across agents

**ID Protection**

Research records use identifiers such as:

- `PLACE-001`
- `RESTAURANT-001`
- `DISH-001`

The Itinerary Agent must preserve the original IDs exactly. It must not invent, replace, or modify identifiers.

**Research Status Values**

| Status | Meaning |
|---|---|
| `RESULTS_FOUND` | Usable research results were found |
| `NO_USABLE_RESULTS` | No usable results were found |
| `DESTINATION_MISSING` | Destination information is missing |
| `NOT_REQUESTED` | The research task was not requested |

**Verification Status Values**

| Status | Meaning |
|---|---|
| `VERIFIED` | Information has supporting evidence |
| `UNVERIFIED` | Information could not be verified |
| `NOT_FOUND` | Required information or source was not found |
| `CONFLICTING` | Available sources contain conflicting information |

Missing URLs must not be fabricated. Missing source information should be represented explicitly and treated as unverified.

### LLM Evaluation

LLM Evaluation focuses on whether model outputs are correct, grounded, and consistent with the original request.

Evaluation areas include:

- Factuality
- Groundedness
- Hallucination detection
- Instruction adherence
- Unsupported claims
- Missing or conflicting source information
- Output consistency

Both deterministic assertions and model-based evaluation methods are considered.

### LLM-as-a-Judge

The Review Agent acts as an evaluator of the generated itinerary.

Its review decisions use three outcomes:

| Decision | Meaning |
|---|---|
| `PASS` | No critical issue identified |
| `PASS_WITH_WARNINGS` | No critical failure, but warnings remain |
| `FAIL` | One or more critical failures identified |

`PASS_WITH_WARNINGS` does not mean that every detail has been independently verified.

**ID Comparison Logic**

| Result | Meaning |
|---|---|
| `EVET` | ID matches the supplied research data |
| `HAYIR` | ID is invented or incorrect |
| `N/A` | ID cannot be verified from available data |

Only `HAYIR` indicates an ID-related failure. `N/A` must not automatically be treated as an invented ID.

Further evaluation topics include:

- False Positive and False Negative
- Judge Accuracy
- Judge Calibration
- Rubric Design
- Review consistency

### Observability with Langfuse

Langfuse is used to observe and analyze workflow execution.

The monitoring focus includes:

- Agent execution traces
- Agent invocation order
- Parallel and sequential execution
- Execution latency
- Token consumption
- Estimated cost
- Workflow debugging

The Python observability module provides a Langfuse Reader for retrieving trace observations.

Current Reader capabilities include:

- Retrieving observations associated with a trace
- Handling cursor-based pagination
- Filtering observations by agent name
- Chronological sorting using observation start times

Initial workflow traces have been inspected, including parallel research execution followed by itinerary generation and review.

Automated agent routing assertions based on Langfuse observations have been implemented and are used by the live integration test scenarios.

### Promptfoo Evaluation

Promptfoo is part of the planned automated LLM evaluation and regression testing approach.

The intended evaluation areas include:

- Deterministic assertions
- LLM rubric evaluation
- Factuality and groundedness
- Hallucination negative controls
- Prompt and model comparisons
- Regression testing

Evaluation suites and their implementation status will be updated as the project progresses.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Main programming language |
| uv | Python environment and package management |
| Pytest | Automated testing |
| Langflow 1.14.0 | Multi-agent orchestration |
| OpenAI GPT-4.1-mini | LLM model |
| Langfuse | Observability and tracing |
| Promptfoo | LLM evaluation |
| Requests | HTTP communication |
| python-dotenv | Environment configuration |

## Project Structure

```text
travel-multi-agent/
├── docs/
├── evaluation/
├── observability/
├── src/
│   └── travel_multi_agent/
│       ├── agents/
│       ├── config/
│       │   └── settings.py
│       ├── models/
│       ├── observability/
│       │   └── langfuse_reader.py
│       ├── orchestration/
│       │   └── langflow_client.py
│       ├── tools/
│       └── main.py
├── tests/
│   ├── agent/
│   ├── e2e/
│   ├── integration/
│   │   └── test_langflow_api.py
│   └── unit/
│       ├── test_langflow_client.py
│       ├── test_langfuse_reader.py
│       └── test_settings.py
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

## Roadmap

- [x] Python project structure and environment setup
- [x] Configuration management with environment variables
- [x] Langflow API client implementation
- [x] Unit tests for settings and API client
- [x] Langfuse Reader implementation
- [x] Langfuse Reader unit tests
- [x] Live Langflow API integration test
- [x] Five-agent workflow architecture
- [x] Initial Langfuse tracing and workflow observation
- [x] Agent routing integration tests
- [ ] Expand agent responsibility and Data Contract tests
- [ ] Build and version the Golden Dataset
- [ ] Implement Promptfoo evaluation suites
- [ ] Evaluate LLM-as-a-Judge accuracy and calibration
- [ ] Add automated regression evaluation
- [ ] Expand end-to-end testing and project documentation

---

# Travel Multi-Agent: AI Testing & LLM Evaluation Framework

Çok agent'lı yapay zekâ sistemleri için **AI Testing, Test Otomasyonu ve LLM Evaluation** odaklı uygulamalı bir projedir.

Proje kapsamında beş agent'tan oluşan bir seyahat planlama iş akışı, **Test Edilen Sistem (System Under Test - SUT)** olarak ele alınmaktadır.

Temel amaç yalnızca agent tabanlı bir uygulama geliştirmek değil; sistemin güvenilirliğini test etmek, agent sorumluluklarını doğrulamak, halüsinasyonları tespit etmek ve yapay zekâ çıktılarının kalitesini ölçmektir.

Proje, geleneksel yazılım test yaklaşımlarını modern LLM değerlendirme yöntemleriyle bir araya getirir.

## Proje Genel Bakış

Sistem, uzmanlaşmış AI agent'larının koordinasyonuyla seyahat planları oluşturur. Her agent'ın tanımlı bir sorumluluğu vardır ve genel iş akışı Supervisor tarafından yönetilir.

Projenin temel test ve değerlendirme alanları:

- Agent yönlendirme ve sorumluluk sınırları
- Agent'lar arası veri tutarlılığı
- Yapılandırılmış çıktı ve ID koruma
- Factuality ve Groundedness
- Halüsinasyon tespiti
- LLM-as-a-Judge güvenilirliği
- İş akışı yürütme ve performans

## Sistem Mimarisi

Test edilen sistem beş agent'tan oluşur:

| Agent | Sorumluluk |
|---|---|
| Supervisor Agent | Kullanıcı isteğini analiz eder ve agent'ları koordine eder |
| Travel Research Agent | Turistik yerleri ve destinasyonları araştırır |
| Restaurant Agent | Restoranları ve yöresel yemekleri araştırır |
| Itinerary Agent | Araştırma sonuçlarından seyahat programı oluşturur |
| Review Agent | Oluşturulan programı mevcut araştırma verilerine göre inceler |

### İş Akışı Orkestrasyonu

Supervisor, kullanıcı isteğine göre ilgili uzman agent'ları dinamik olarak yönlendirir.

Kapsamlı bir seyahat planlama isteğinde:

1. Travel Research ve Restaurant Research paralel çalışabilir.
2. Itinerary Agent toplanan araştırma verilerini kullanır.
3. Review Agent oluşturulan seyahat programını değerlendirir.

Itinerary ve Review agent'ları bağımsız web araştırması yapmaz. Çıktıları kendilerine sağlanan verilere dayanmalıdır.

## Test ve Değerlendirme Stratejisi

Projenin ana odağı, çok agent'lı iş akışının davranışını ve çıktı kalitesini test etmektir.

| Test Katmanı | Kapsam | Durum |
|---|---|---|
| Unit Testing | Settings, Langflow client ve Langfuse Reader | Tamamlandı |
| Integration Testing | Python client ve Langflow API | Tamamlandı |
| Agent Routing Testing | Beklenen, eksik ve tekrarlanan agent çağrılarının kontrolü | Tamamlandı |
| Agent Responsibility Testing | Agent görev ve sorumluluk sınırları | Devam ediyor |
| Data Contract Testing | Yapılandırılmış veri ve ID koruma | Devam ediyor |
| LLM Evaluation | Factuality, groundedness ve halüsinasyon | Devam ediyor |
| End-to-End Testing | Uçtan uca multi-agent iş akışı | Devam ediyor |
| Regression Testing | Golden Dataset tabanlı değerlendirme | Planlandı |

### Python Test Otomasyonu

Python tabanlı otomatik testler Pytest ile gerçekleştirilmektedir.

Mevcut unit test kapsamı:

- Ortam konfigürasyonu doğrulama
- Zorunlu konfigürasyon değerleri
- Timeout doğrulaması
- Langflow client başlatma
- HTTP istek yönetimi
- Bağlantı ve timeout hataları
- Geçersiz JSON yanıtlarının yönetimi
- Langfuse observation kayıtlarının alınması
- Cursor tabanlı pagination
- Agent observation filtreleme ve kronolojik sıralama

**Unit testleri çalıştırma:**

```bash
uv run pytest tests/unit -v
```

**Canlı Langflow integration testlerini çalıştırma (PowerShell):**

```powershell
$env:RUN_LANGFLOW_INTEGRATION_TESTS="true"
uv run pytest tests/integration -v
```

Integration testleri isteğe bağlıdır ve çalışan bir Langflow instance'ı ile geçerli konfigürasyon gerektirir.

### Agent Routing Testing

Agent yönlendirmesi; Pytest, Langflow API ve Langfuse observation kayıtları kullanılarak canlı integration testleriyle doğrulanmaktadır.

Testler, Supervisor'ın kullanıcı isteğine göre beklenen uzman agent'ları çağırıp çağırmadığını kontrol eder.

Mevcut integration test paketi dört senaryoyu kapsar:

| Senaryo | Beklenen Agent Çağrıları |
|---|---|
| Yalnızca Seyahat | `travel_research` |
| Yalnızca Restoran | `restaurant_research` |
| Planlama + Review | `travel_research`, `itinerary_planning`, `review_validation` |
| Tam İş Akışı | `travel_research`, `restaurant_research`, `itinerary_planning`, `review_validation` |

Routing kontrolleri şu durumları doğrular:

- Beklenen agent çağrıları
- Zorunlu agent çağrılarının eksik olması
- Agent'ların birden fazla kez çağrılması

**Agent Routing integration testlerini çalıştırma:**

```powershell
$env:RUN_LANGFLOW_INTEGRATION_TESTS="true"
uv run pytest tests/integration/test_langflow_api.py -v -s
```

**Son test çalıştırması:**

- Tarih: 27 Aralık 2026
- Çalıştırılan senaryo: 4
- Başarılı: 4
- Başarısız: 0
- Çalışma süresi: 295.57 saniye

Dört routing integration senaryosunun tamamı başarılı olmuştur.

### Langflow'u Yerel Ortamda Başlatma

Multi-agent iş akışı Langflow kullanılarak yönetilmektedir.

**Langflow'u başlatma (PowerShell):**

```powershell
.\.venv-langflow\Scripts\langflow.exe run --env-file .\.env
```

Langflow başladıktan sonra yerel arayüze erişilebilir:

http://localhost:7860

**Ortam bilgileri:**

- Python: 3.12.16
- Langflow: 1.14.0
- Sanal ortam: `.venv-langflow`
- Konfigürasyon: Proje kök dizinindeki `.env` dosyası

`.env` dosyası yerel konfigürasyon ve API kimlik bilgilerini içerir. Versiyon kontrolüne eklenmemelidir.

### Agent Testing ve Data Contract Doğrulama

Her agent'ın belirlenmiş bir görev alanı vardır. Testlerin amacı agent'ların sorumluluklarına uygun davranıp davranmadığını ve görev alanlarının dışına çıkıp çıkmadığını kontrol etmektir.

Temel doğrulama alanları:

- Doğru agent yönlendirmesi
- Agent görev sınırları
- Araştırma yürütme ve veri aktarımı
- Yapılandırılmış çıktı tutarlılığı
- Data Contract uyumluluğu
- Agent'lar arasında entity ID koruma

**ID Protection**

Araştırma kayıtlarında aşağıdaki gibi tanımlayıcılar kullanılır:

- `PLACE-001`
- `RESTAURANT-001`
- `DISH-001`

Itinerary Agent, orijinal ID değerlerini birebir korumalıdır. Yeni ID uydurmamalı, mevcut ID'leri değiştirmemeli veya başka ID ile değiştirmemelidir.

**Research Status Değerleri**

| Durum | Anlamı |
|---|---|
| `RESULTS_FOUND` | Kullanılabilir araştırma sonuçları bulundu |
| `NO_USABLE_RESULTS` | Kullanılabilir sonuç bulunamadı |
| `DESTINATION_MISSING` | Destinasyon bilgisi eksik |
| `NOT_REQUESTED` | Araştırma görevi istenmedi |

**Verification Status Değerleri**

| Durum | Anlamı |
|---|---|
| `VERIFIED` | Bilgi destekleyici kanıtlarla doğrulandı |
| `UNVERIFIED` | Bilgi doğrulanamadı |
| `NOT_FOUND` | Gerekli bilgi veya kaynak bulunamadı |
| `CONFLICTING` | Mevcut kaynaklar çelişkili bilgiler içeriyor |

Eksik URL bilgileri uydurulmamalıdır. Kaynak bilgisi bulunamadığında bu durum açıkça belirtilmeli ve bilgi doğrulanmamış kabul edilmelidir.

### LLM Evaluation

LLM Evaluation, model çıktılarının doğruluğunu, kaynaklara dayalı olup olmadığını ve orijinal kullanıcı isteğiyle tutarlılığını değerlendirir.

Değerlendirme alanları:

- Factuality
- Groundedness
- Halüsinasyon tespiti
- Talimatlara uyum
- Desteklenmeyen iddialar
- Eksik veya çelişkili kaynak bilgileri
- Çıktı tutarlılığı

Hem deterministik assertion'lar hem de model tabanlı değerlendirme yöntemleri ele alınmaktadır.

### LLM-as-a-Judge

Review Agent, oluşturulan seyahat programını değerlendiren bir kontrol mekanizması olarak görev yapar.

Üç farklı değerlendirme sonucu kullanılır:

| Karar | Anlamı |
|---|---|
| `PASS` | Kritik bir sorun tespit edilmedi |
| `PASS_WITH_WARNINGS` | Kritik hata yok ancak uyarılar mevcut |
| `FAIL` | Bir veya daha fazla kritik hata tespit edildi |

`PASS_WITH_WARNINGS`, her detayın bağımsız olarak doğrulandığı anlamına gelmez.

**ID Karşılaştırma Mantığı**

| Sonuç | Anlamı |
|---|---|
| `EVET` | ID sağlanan araştırma verileriyle eşleşiyor |
| `HAYIR` | ID uydurulmuş veya hatalı |
| `N/A` | ID mevcut veriler üzerinden doğrulanamıyor |

Yalnızca `HAYIR`, ID kaynaklı hata anlamına gelir. `N/A` otomatik olarak uydurulmuş ID şeklinde değerlendirilmemelidir.

Diğer değerlendirme konuları:

- False Positive ve False Negative
- Judge Accuracy
- Judge Calibration
- Rubric Design
- Review tutarlılığı

### Langfuse ile Observability

Langfuse, iş akışının yürütülmesini gözlemlemek ve analiz etmek için kullanılmaktadır.

İzleme alanları:

- Agent execution trace'leri
- Agent çağrılma sırası
- Paralel ve sıralı çalışma
- Çalışma süresi (latency)
- Token tüketimi
- Tahmini maliyet
- İş akışı hata ayıklama

Python observability modülü, Langfuse trace kayıtlarını okumak için bir Reader sağlar.

Mevcut Reader yetenekleri:

- Bir trace'e ait observation kayıtlarını getirme
- Cursor tabanlı pagination yönetimi
- Agent adına göre observation filtreleme
- Başlangıç zamanına göre kronolojik sıralama

Paralel araştırma yürütülmesi ve ardından itinerary oluşturma ile review aşamalarına geçilmesi dahil olmak üzere ilk workflow trace'leri incelenmiştir.

Langfuse observation kayıtlarını kullanan otomatik agent routing assertion'ları uygulanmış ve canlı integration testlerinde kullanılmaktadır.

### Promptfoo Evaluation

Promptfoo, otomatik LLM değerlendirme ve regresyon testleri yaklaşımının bir parçasıdır.

Planlanan değerlendirme alanları:

- Deterministic assertions
- LLM rubric evaluation
- Factuality ve groundedness
- Halüsinasyon negatif kontrolleri
- Prompt ve model karşılaştırmaları
- Regresyon testleri

Değerlendirme paketlerinin uygulama ve tamamlanma durumları proje ilerledikçe güncellenecektir.

## Teknoloji Yığını

| Teknoloji | Kullanım Amacı |
|---|---|
| Python 3.12 | Ana programlama dili |
| uv | Python ortam ve paket yönetimi |
| Pytest | Otomatik test |
| Langflow 1.14.0 | Multi-agent orkestrasyonu |
| OpenAI GPT-4.1-mini | LLM modeli |
| Langfuse | Observability ve tracing |
| Promptfoo | LLM değerlendirme |
| Requests | HTTP iletişimi |
| python-dotenv | Ortam konfigürasyonu |

## Proje Yapısı

```text
travel-multi-agent/
├── docs/
├── evaluation/
├── observability/
├── src/
│   └── travel_multi_agent/
│       ├── agents/
│       ├── config/
│       │   └── settings.py
│       ├── models/
│       ├── observability/
│       │   └── langfuse_reader.py
│       ├── orchestration/
│       │   └── langflow_client.py
│       ├── tools/
│       └── main.py
├── tests/
│   ├── agent/
│   ├── e2e/
│   ├── integration/
│   │   └── test_langflow_api.py
│   └── unit/
│       ├── test_langflow_client.py
│       ├── test_langfuse_reader.py
│       └── test_settings.py
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

## Yol Haritası

- [x] Python proje yapısı ve ortam kurulumu
- [x] Environment variable tabanlı konfigürasyon yönetimi
- [x] Langflow API client geliştirilmesi
- [x] Settings ve API client unit testleri
- [x] Langfuse Reader geliştirilmesi
- [x] Langfuse Reader unit testleri
- [x] Canlı Langflow API integration testi
- [x] Beş agent'lı iş akışı mimarisi
- [x] Langfuse tracing ve ilk workflow gözlemleri
- [x] Agent routing integration testleri
- [ ] Agent sorumluluk ve Data Contract testlerinin genişletilmesi
- [ ] Golden Dataset oluşturulması ve versiyonlanması
- [ ] Promptfoo evaluation paketlerinin uygulanması
- [ ] LLM-as-a-Judge accuracy ve calibration değerlendirmesi
- [ ] Otomatik regresyon değerlendirmesi eklenmesi
- [ ] End-to-end testlerin ve proje dokümantasyonunun genişletilmesi