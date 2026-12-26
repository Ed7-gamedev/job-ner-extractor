import string

# Normalization map: lowercase -> official canonical form
NORMALIZATION_MAP = {
    # JavaScript
    "js": "JavaScript", "javascript": "JavaScript", "java script": "JavaScript",

    # Node
    "node": "Node.js", "node.js": "Node.js", "nodejs": "Node.js",

    # TypeScript
    "ts": "TypeScript", "typescript": "TypeScript",

    # Python
    "python": "Python",

    # Java
    "java": "Java",

    # PHP
    "php": "PHP",

    # SQL
    "sql": "SQL", "nosql": "NoSQL", "no-sql": "NoSQL",

    # HTML / CSS
    "html": "HTML", "html5": "HTML5", "css": "CSS", "css3": "CSS3",

    # API
    "api": "API", "apis": "API", "api rest": "API REST", "rest": "REST",
    "restful": "RESTful", "graphql": "GraphQL", "soap": "SOAP",

    # Cloud
    "aws": "AWS", "gcp": "GCP", "azure": "Azure",
    "google cloud": "Google Cloud", "firebase": "Firebase",
    "aws s3": "AWS S3", "aws ses": "AWS SES", "aws sqs": "AWS SQS", "aws sns": "AWS SNS",
    "s3": "S3", "ses": "SES", "sqs": "SQS", "sns": "SNS", "ec2": "EC2", "lambda": "Lambda",

    # Databases
    "mysql": "MySQL", "postgresql": "PostgreSQL", "postgres": "PostgreSQL",
    "mongodb": "MongoDB", "mongo": "MongoDB", "redis": "Redis",
    "elasticsearch": "Elasticsearch", "sqlite": "SQLite", "mariadb": "MariaDB",
    "dynamodb": "DynamoDB", "cassandra": "Cassandra", "oracle": "Oracle",
    "sql server": "SQL Server",

    # Frameworks Backend
    "django": "Django", "flask": "Flask", "fastapi": "FastAPI",
    "laravel": "Laravel", "symfony": "Symfony",
    "spring": "Spring", "spring boot": "Spring Boot",
    ".net": ".NET", ".net core": ".NET Core", "asp.net": "ASP.NET",
    "express": "Express", "nestjs": "NestJS",

    # Frameworks Frontend
    "react": "React", "react.js": "React", "reactjs": "React",
    "react native": "React Native",
    "angular": "Angular", "vue": "Vue.js", "vue.js": "Vue.js",
    "next.js": "Next.js", "nextjs": "Next.js",
    "nuxt.js": "Nuxt.js", "svelte": "Svelte", "flutter": "Flutter",

    # Tools
    "git": "Git", "github": "GitHub", "gitlab": "GitLab",
    "docker": "Docker", "kubernetes": "Kubernetes", "k8s": "Kubernetes",
    "terraform": "Terraform", "ansible": "Ansible", "jenkins": "Jenkins",

    # Practices
    "ci/cd": "CI/CD", "tdd": "TDD", "solid": "SOLID",
    "design patterns": "Design Patterns",
    "pair programming": "Pair Programming",
    "code review": "Code Review",

    # PT-BR Paraphrases
    "integração contínua": "CI/CD",
    "entrega contínua": "CI/CD",
    "desenvolvimento orientado a testes": "TDD",
    "revisão de código": "Code Review",
    "programação em par": "Pair Programming",
    "testes unitários": "Unit Testing",

    # Work Model
    "home office": "Remoto",
    "remote": "Remoto",
    "fully remote": "Remoto",
    "remoto": "Remoto",
    "presencial": "Presencial",
    "híbrido": "Híbrido",
    "on-site": "Presencial",
    "in-office": "Presencial",

    # Go/Golang
    "go": "Go", "golang": "Go",

    # Rust / C
    "rust": "Rust", "kotlin": "Kotlin", "swift": "Swift",
    "c#": "C#", "c++": "C++",

    # Level
    "superior": "Superior Completo",
    "superior completo": "Superior Completo",
}

# Acronyms that should NEVER be treated with title()
ACRONYMS = {
    "AWS", "GCP", "API", "REST", "SQL", "HTML", "CSS", "PHP", "CI/CD", "TDD",
    "AWS S3", "AWS SES", "AWS SQS", "AWS SNS", "S3", "SES", "SQS", "SNS",
    "EC2", "Lambda", "NoSQL", "UI", "UX", "JWT", "SDK", "SDK", "ORM",
    "HTTP", "HTTPS", "XML", "JSON", "YAML", "CSV", "SRE", "LLMs", "NLP",
    "SLA", "SLO", "SLI", "MLOps", "API REST", "RESTful",
}

# Tools that must ALWAYS be kept lowercase
EXACT_CASE_TOOLS = {"npm", "yarn", "macos", "ios", "grpc"}


def normalize_entity(text: str, label: str):
    """Cleans and standardizes extracted text based on rules and aliases."""

    # Removes loose punctuation at the ends (except for salaries)
    if label not in ["SALARY"]:
        clean_text = text.strip(string.punctuation + " \n\r\t–")
    else:
        clean_text = text.strip(" \n\r\t")

    if not clean_text:
        return ""

    lower_text = clean_text.lower()

    # 1. Highest priority: lookup in the normalization map
    if lower_text in NORMALIZATION_MAP:
        return NORMALIZATION_MAP[lower_text]

    # 1.5. Tools with exact case (npm, yarn)
    if lower_text in EXACT_CASE_TOOLS:
        return lower_text

    # Structured processing for EXPERIENCE
    if label == "EXPERIENCE":
        import re
        nums = re.findall(r'\d+', clean_text)
        if len(nums) >= 2:
            return {"min": int(nums[0]), "max": int(nums[1])}
        elif len(nums) == 1:
            return {"min": int(nums[0]), "max": None}
        return {"min": None, "max": None}

    # 2. If it's a known acronym, return in uppercase
    if clean_text.upper() in ACRONYMS:
        return clean_text.upper()

    # 3. Smart capitalization: preserves acronyms within compound strings
    if label in ["SKILL", "FRAMEWORK", "DATABASE", "CLOUD", "CARGO", "CARGO_PHRASE", "TOOL", "CONCEPT", "EDUCATION"]:
        words = clean_text.split()
        result = []
        for word in words:
            if word.upper() in ACRONYMS or word.upper() == word:
                result.append(word.upper() if len(word) <= 4 else word)
            elif word.lower() in EXACT_CASE_TOOLS:
                result.append(word.lower())
            else:
                result.append(word.capitalize())
        return " ".join(result)

    return clean_text
