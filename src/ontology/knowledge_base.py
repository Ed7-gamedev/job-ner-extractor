# Centralized Knowledge Base (Ontology)

ONTOLOGY = {
    # == NATIVE SKILLS ==
    "SKILL": [
        # Programming Languages
        "Python", "Java", "C#", "C++", "C", "SQL", "NoSQL", "HTML", "HTML5", "CSS", "CSS3",
        "JavaScript", "JS", "TypeScript", "TS", "Ruby", "Go", "Golang", "Rust", "PHP", "Kotlin",
        "Swift", "Dart", "Scala", "R", "Lua", "Julia", "Haskell", "Elixir", "Clojure", "F#",
        "Groovy", "Shell Script", "Bash", "PowerShell", "Objective-C", "MATLAB", "Perl",
        "Assembly", "Delphi", "ABAP", "VB.NET", "VBScript", "PL/SQL", "T-SQL",

        # Protocols and Formats
        "JSON", "XML", "CSV", "YAML", "TOML", "Markdown",
        "TCP/IP", "HTTP/2", "WebSocket", "OAuth2", "SAML", "LDAP",
        "GraphQL", "SOAP", "REST", "RESTful", "API REST", "API", "APIs",
        "DOM", "WebAssembly", "WebGL",

        # Engineering Concepts
        "Algorithms", "Data Structures", "Cryptography", "Blockchain",
        "Microservices", "Serverless", "Event-Driven", "SOA",
        "Clean Code", "Refactoring", "Technical Debt",
        "Machine Learning", "Deep Learning", "Computer Vision", "NLP", "LLMs",
        "Data Science", "Big Data", "Data Warehouse", "Data Lake", "ETL", "ELT",

        # Process Skills
        "GitOps", "DevOps", "SRE",
    ],

    # == FRAMEWORKS AND LIBS ==
    "FRAMEWORK": [
        # Backend (Java, Python, PHP, Node, Go, etc.)
        "Spring Boot", "Spring MVC", "Spring Cloud", "Spring", "Hibernate", "JPA", "MyBatis",
        "Django", "Flask", "FastAPI",
        "Laravel", "Symfony", "CodeIgniter", "CakePHP", "Phalcon", "Slim", "Lumen", "Yii",
        "Livewire", "Laravel Nova",
        "Express", "NestJS", "AdonisJS", "LoopBack", "FeathersJS", "SailsJS",
        "Node.js", "NodeJS",
        "Gin", "Fiber", "Echo", "Buffalo",
        "Play", "Akka", "Micronaut", "Quarkus",
        ".NET Core", ".NET 8", ".NET 7", ".NET 6", ".NET", "ASP.NET MVC", "ASP.NET",
        "Entity Framework", "Dapper", "NHibernate", "Blazor",

        # Frontend & UI
        "React Native", "React",
        "Angular", "Vue.js", "Vue", "Svelte", "SolidJS",
        "Next.js", "Nuxt.js", "Gatsby", "Remix", "Blitz.js",
        "Ember.js", "Backbone.js", "Knockout.js", "jQuery",
        "Ionic", "Cordova", "Electron",
        "Qt", "Tkinter",

        # CSS & Styling
        "Tailwind CSS", "Bootstrap", "Bulma", "Foundation",
        "Material UI", "Ant Design", "Chakra UI", "Styled Components",
        "Sass", "Less", "Stylus",

        # Mobile
        "Jetpack Compose", "SwiftUI", "Xamarin", "Flutter",

        # Testing & Quality
        "Jest", "Mocha", "Chai", "Jasmine", "Karma", "Cypress", "Playwright", "Puppeteer",
        "Selenium", "Appium", "Cucumber", "SpecFlow", "RSpec", "Capybara", "PHPUnit",
        "Codeception", "PyTest", "JUnit", "TestNG", "Mockito", "PowerMock",
        "Sinon", "Nock", "Supertest", "Enzyme", "React Testing Library", "Detox",
        "XCUITest", "Espresso",

        # Data Science & AI
        "PyTorch Lightning", "Transformers", "OpenCV", "spaCy", "NLTK", "Scikit-image",
        "XGBoost", "LightGBM", "CatBoost", "Hugging Face",
        "TensorFlow.js", "Streamlit", "Dash", "Gradio",
        "LangChain", "OpenAI API",
        "Pandas", "NumPy", "Scikit-learn", "TensorFlow", "PyTorch", "Keras",
    ],

    # == TOOLS ==
    "TOOL": [
        # Version Control
        "Git", "GitHub", "GitLab", "Bitbucket",

        # Containers & Orchestration
        "Docker Compose", "Docker Swarm", "Docker",
        "Kubernetes", "K8s", "Helm", "Rancher", "Nomad",
        "Vagrant", "Packer", "Consul",

        # IaC & CI/CD
        "Terraform", "Ansible", "Jenkins",

        # Build & Dependency Management
        "Maven", "Gradle", "Ant", "Grunt", "Gulp",
        "Webpack", "Vite", "Parcel", "Rollup", "Browserify", "Babel",
        "ESLint", "Prettier", "Stylelint", "Husky", "Lint-staged",
        "npm", "Yarn", "pnpm", "Composer", "Pip", "Poetry", "Conda",
        "Bundler", "Cargo", "NuGet",

        # Monitoring & Logging
        "Prometheus", "Grafana", "ELK Stack", "Splunk", "Datadog",
        "New Relic", "AppDynamics", "Dynatrace", "Sentry", "LogRocket",
        "Logstash", "Kibana", "Fluentd", "Loki", "Jaeger", "Zipkin",

        # IDEs & Editors
        "Visual Studio Code", "IntelliJ IDEA", "PyCharm", "WebStorm", "PhpStorm",
        "RubyMine", "GoLand", "Rider", "CLion", "Android Studio", "Xcode",
        "Eclipse", "NetBeans", "Vim", "Neovim", "Emacs",

        # Collaboration & Productivity
        "Jira", "Confluence", "Trello", "Asana", "Monday", "Notion", "Slack",
        "Microsoft Teams", "Zoom", "Discord", "Miro",
        "Figma", "Sketch", "Adobe XD", "InVision",
        "Postman",
    ],

    # == DATABASES ==
    "DATABASE": [
        # Relational
        "MySQL", "PostgreSQL", "Postgres", "SQL Server", "Oracle", "MariaDB", "SQLite",
        "H2", "Derby", "HSQLDB", "Percona", "CockroachDB", "TiDB", "SingleStore",

        # NoSQL - Document / Key-Value
        "MongoDB", "Mongo", "Couchbase", "CouchDB", "DocumentDB",
        "Cosmos DB", "Firestore", "Redis", "Memcached", "Hazelcast",
        "Apache Ignite", "GridGain", "Riak",

        # NoSQL - Column
        "Cassandra", "HBase", "ScyllaDB",

        # NoSQL - Graph
        "Neo4j", "OrientDB", "ArangoDB",

        # Data Warehouse & Analytics
        "Snowflake", "BigQuery", "Redshift", "Athena", "Azure Synapse",
        "ClickHouse", "Apache Druid", "Apache Pinot", "Presto", "Trino",

        # Streaming & Big Data
        "Kafka", "Apache Spark", "Apache Flink", "Hadoop",

        # Time Series & Busca
        "InfluxDB", "TimescaleDB", "Graphite",
        "ElasticSearch", "Elasticsearch", "Solr", "OpenSearch",
        "Typesense", "Meilisearch", "Algolia",

        # Vector DBs (IA)
        "Pinecone", "Milvus", "Weaviate", "Chroma", "Qdrant", "Zilliz",
    ],

    # == CLOUD & INFRA ==
    "CLOUD": [
        # Main Providers (specific services BEFORE parent)
        "Amazon Web Services",
        "AWS Fargate", "AWS ECS", "AWS EKS", "AWS Lambda",
        "AWS S3", "AWS SES", "AWS SQS", "AWS SNS", "AWS EC2",
        "API Gateway", "Kinesis", "Glue", "EMR",
        "CloudFront", "Route 53", "CloudWatch", "CloudTrail",
        "AWS",

        "Azure Virtual Machines", "Azure Blob Storage", "Azure SQL Database",
        "Azure Cosmos DB", "Azure Functions", "Azure App Service",
        "Azure Kubernetes Service", "Azure DevOps", "Azure Monitor",
        "Azure",

        "Google Compute Engine", "Google Cloud Storage",
        "Cloud Firestore", "Cloud Functions", "Google Kubernetes Engine",
        "Cloud Dataflow", "Cloud Pub/Sub",
        "GCP", "Google Cloud",

        # PaaS & Serverless
        "Vercel", "Netlify", "Firebase", "Amplify", "Railway", "Render",
        "Fly.io", "Northflank", "Porter", "Cloudflare Workers",

        # Alternative Providers
        "DigitalOcean", "Linode", "Vultr", "Hetzner", "OVHcloud",
        "Scaleway", "UpCloud", "Oracle Cloud", "IBM Cloud",
        "Alibaba Cloud", "Tencent Cloud", "Huawei Cloud", "Heroku",

        # CDN & Networking
        "Cloudflare", "Fastly", "Akamai", "StackPath", "BunnyCDN", "KeyCDN",

        # Generic aliases (last to avoid swallowing compound terms)
        "S3", "SES", "SQS", "SNS", "EC2", "Lambda",
    ],

    # == CONCEPTS AND PRACTICES ==
    "CONCEPT": [
        # Agile Methodologies
        "Agile", "Scrum", "Kanban", "XP", "Lean", "SAFe",
        "DevSecOps", "GitOps", "Waterfall", "RUP", "Prince2", "Management 3.0",

        # Engineering Practices
        "CI/CD", "TDD", "Test Driven Development",
        "Pair Programming", "Code Review", "Design Patterns",
        "SOLID", "DRY", "KISS", "YAGNI", "GRASP",
        "MVC", "MVP", "MVVM", "MVI",
        "Clean Architecture", "Hexagonal Architecture", "Onion Architecture",
        "Microservices", "Monolithic", "Serverless",
        "Event-Driven Architecture", "Service-Oriented Architecture",
        "Layered Architecture", "N-Tier", "Peer-to-Peer",

        # Testing & Quality
        "QA", "Testes Automatizados",
        "Unit Testing", "Integration Testing", "End-to-End Testing",
        "Functional Testing", "Performance Testing", "Load Testing",
        "Stress Testing", "Usability Testing", "Security Testing",
        "Penetration Testing", "Mutation Testing", "Contract Testing",
        "Chaos Engineering",

        # SRE & Observabilidade
        "Observability", "Monitoring", "Logging", "Tracing",
        "SLI", "SLO", "SLA", "Error Budget",
        "Incident Management", "On-call",

        # MLOps & DataOps
        "MLOps", "LLMOps", "DataOps",
        "Data Governance", "Data Quality", "Data Privacy",
        "Data Lakehouse", "Data Mart",
        "Batch Processing", "Stream Processing",

        # Machine Learning Concepts
        "Supervised Learning", "Unsupervised Learning", "Reinforcement Learning",
        "Neural Networks", "CNN", "RNN", "LSTM", "Transformer",
        "Fine-tuning", "Transfer Learning",
        "Hyperparameter Tuning", "Feature Engineering",
        "F1-score", "precision", "recall",

        # PT-BR terms (Mapped to canonical form in the normalizer)
        "integração contínua",
        "desenvolvimento orientado a testes",
        "entrega contínua",
        "testes unitários",
        "revisão de código",
        "programação em par",
    ],

    # == CARGO (Compound Titles with Specialty) ==
    # NOTE: Longer terms must come BEFORE shorter ones (already ensured by SkillMatcher)
    "CARGO": [
        # Developers with specialty
        "Desenvolvedor Full Stack", "Desenvolvedor Fullstack",
        "Desenvolvedor Frontend", "Desenvolvedor Front-End", "Desenvolvedor Front End",
        "Desenvolvedor Backend", "Desenvolvedor Back-End", "Desenvolvedor Back End",
        "Desenvolvedor Mobile", "Desenvolvedor Android", "Desenvolvedor iOS",
        "Desenvolvedor Java", "Desenvolvedor Python", "Desenvolvedor PHP",
        "Desenvolvedor Node", "Desenvolvedor NodeJS", "Desenvolvedor Node.js",
        "Desenvolvedor React", "Desenvolvedor Angular", "Desenvolvedor Vue",
        "Desenvolvedor .NET", "Desenvolvedor C#", "Desenvolvedor Go",
        "Desenvolvedor Rust", "Desenvolvedor Kotlin", "Desenvolvedor Swift",
        "Desenvolvedor Ruby", "Desenvolvedor Scala",
        "Desenvolvedor Senior", "Desenvolvedor Sênior", "Desenvolvedor Pleno", "Desenvolvedor Junior",

        # Software Engineer
        "Software Engineer", "Senior Software Engineer", "Staff Software Engineer",
        "Principal Software Engineer",

        # Engineers
        "Engenheiro de Software", "Engenheiro de Dados", "Engenheiro de IA",
        "Engenheiro DevOps", "Engenheiro Cloud", "Engenheiro de Plataforma",
        "Engenheiro de Confiabilidade de Site",

        # Analysts
        "Analista de Sistemas", "Analista de Dados", "Analista de Segurança",
        "Analista de Negócios", "Analista de Testes", "Analista de QA",
        "Analista Programador",

        # Architects
        "Arquiteto de Soluções", "Arquiteto de Software", "Arquiteto Cloud",
        "Arquiteto de Dados",

        # Scientists
        "Cientista de Dados", "Pesquisador de IA",

        # Tech Leads / Managers
        "Tech Lead", "Technical Lead", "Engineering Manager",
        "Product Manager", "Product Owner",
        "Scrum Master", "Agile Coach",
        "UX Designer", "UI Designer", "Product Designer",
        "DevOps Engineer", "SRE", "Platform Engineer",
        "Data Engineer", "ML Engineer", "MLOps Engineer",
        "Security Engineer", "QA Engineer",

        # Generic titles (last since they are short and can be absorbed by compounds)
        "Desenvolvedor", "Developer",
    ],

    "EDUCATION": [
        # Academic Degrees
        "Superior Completo", "Superior", "Bacharelado", "Mestrado", "Doutorado",

        # Courses / Majors
        "Análise e Desenvolvimento de Sistemas", "Sistemas de Informação",
        "Ciência da Computação", "Engenharia da Computação", "Engenharia de Software",
        "Engenharia Elétrica", "Engenharia de Controle e Automação",
        "Ciência de Dados", "Inteligência Artificial",
        "Matemática", "Estatística", "Física",
        "Design Gráfico", "Design de Produto", "Design de Interação",
        "Administração", "Economia", "Tecnologia da Informação",

        # AWS Certifications
        "AWS Certified Solutions Architect", "AWS Certified Developer",
        "AWS Certified SysOps", "AWS Certified DevOps Engineer",
        "AWS Certified Cloud Practitioner",

        # Azure Certifications
        "Microsoft Certified: Azure Developer Associate",
        "Microsoft Certified: Azure Solutions Architect Expert",
        "AZ-104", "AZ-204",

        # Google Certifications
        "Google Associate Cloud Engineer", "Google Professional Cloud Architect",
        "Google Professional Data Engineer",

        # Certificações DevOps/Infra
        "HashiCorp Certified: Terraform Associate",
        "Certified Kubernetes Administrator (CKA)",
        "Certified Kubernetes Application Developer (CKAD)",
        "Docker Certified Associate",

        # Management Certifications
        "Scrum Master Certified (CSM)", "Professional Scrum Master (PSM)",
        "SAFe Agilist", "ITIL Foundation", "PMP", "CAPM",

        # Security Certifications
        "CISSP", "CEH", "OSCP", "CompTIA Security+", "CompTIA Network+",
        "CCNA", "CCNP",

        # Others
        "Oracle Certified Professional", "Java SE Programmer",
        "MongoDB Certified Developer", "Snowflake SnowPro Core Certification",
        "Tableau Desktop Specialist", "Power BI Data Analyst Associate",
    ],
}

# Semantic Action Verbs — To discard CARGO False Positives
ACTION_VERBS = {
    "desenvolver", "analisar", "realizar", "criar", "sustentar", "participar",
    "apoiar", "contribuir", "manter", "mapear", "rotular", "classificar", "avaliar",
    "desenvolvimento", "implementar", "projetar", "documentar", "testar", "depurar",
    "otimizar", "refatorar", "integrar", "configurar", "automatizar", "implantar",
    "liderar", "coordenar", "facilitar", "mentorar", "treinar", "gerenciar",
    "planejar", "executar", "monitorar", "solucionar", "identificar", "corrigir",
    "validar", "verificar", "garantir", "assegurar", "definir", "estabelecer",
    "colaborar", "comunicar", "reportar", "apresentar", "demonstrar", "explicar",
    
    # EN Action Verbs
    "troubleshoot", "debug", "integrate", "optimize", "develop", "maintain", 
    "lead", "collaborate", "write", "conduct", "stay", "build", "design", "manage",
    "create", "participate", "ensure", "provide", "support", "deliver", "architect"
}
