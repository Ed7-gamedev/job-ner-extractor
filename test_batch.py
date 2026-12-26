import json
import time
from src.parsers.pipeline import ExtractionPipeline

TEST_JOBS = [
    # 1. Frontend com anos de experiência
    """Procuramos um Desenvolvedor React Sênior com 5+ anos de experiência.
    Requisitos: ReactJS, TypeScript, Next.js, e Redux.
    Salário: R$ 15.000,00 - R$ 18.000,00 CLT.
    Trabalho 100% remoto.""",

    # 2. Backend Cloud em inglês
    """We are hiring a Backend Engineer to work on-site in London.
    You must have strong skills in Python, Django, AWS S3, and Docker.
    Knowledge of CI/CD and Microservices is a plus.
    Salary up to £ 80k/yr.""",

    # 3. Data Science misturado
    """Vaga para Cientista de Dados Sênior (PJ).
    Precisamos de alguém com domínio em Python, Pandas, Machine Learning e SQL.
    Diferencial: vivência com AWS e PyTorch.
    Salário: 15k - 20k BRL / mês, modelo híbrido.""",

    # 4. DevOps puro
    """Engenheiro DevOps pleno.
    O candidato ideal terá experiência com Kubernetes, Terraform, AWS e Jenkins.
    Desejável conhecimento em Shell Script e Linux.
    Contrato PJ, trabalho totalmente remoto. R$ 12.000 / mês.""",

    # 5. Fullstack com ferramentas variadas
    """Desenvolvedor Full Stack procurado para trabalhar home office.
    Stack: Node.js, Express, Vue.js e MongoDB.
    Conhecimento de Git, GitHub e TDD é essencial.
    Formato CLT, salário R$ 8.000,00.""",

    # 6. Tech Lead com conceitos
    """Vaga: Tech Lead para liderar equipe ágil.
    Habilidades: Design Patterns, Clean Architecture, Code Review, Scrum.
    Stack técnica: Java, Spring Boot, PostgreSQL.
    Salário: R$ 20.000 a R$ 25.000. Híbrido.""",

    # 7. Mobile Android/iOS
    """Desenvolvedor Mobile Pleno (Android/iOS).
    Necessário: Flutter, React Native, Kotlin, Swift.
    Experiência com publicação nas lojas (App Store e Google Play).
    Trabalho presencial. R$ 10.000/mês CLT.""",

    # 8. QA Engineer
    """Oportunidade para QA Engineer.
    Experiência com testes automatizados, Selenium, Cypress e Jest.
    Noções de CI/CD e integração contínua.
    Salário: R$ 6.000 - R$ 9.000, modelo remoto.""",

    # 9. Vaga confusa (teste de robustez e falsos positivos)
    """Procuramos alguém para to Lead a equipe. Você deve programar em Python, 
    ajudar no Code Review e ter boa comunicação. O salário é de US$ 5.000/month.
    Trabalhe do seu jeito (Remoto).""",

    # 10. Engenheiro de Segurança
    """Engenheiro de Segurança Cloud.
    Foco em AWS, IAM, Security Groups e redes.
    Desejável certificação AWS Certified Security.
    Remuneração: 18k a 22k BRL PJ. Híbrido."""
]

def run_batch_tests():
    print("Iniciando bateria de testes...")
    
    # Vamos usar use_semantic=False para focar primariamente no NER + Regex + SkillMatcher
    # já que o objetivo principal é validar o NER treinado e as regex ajustadas.
    pipeline = ExtractionPipeline(use_semantic=False)
    
    total_time = 0
    
    for i, text in enumerate(TEST_JOBS, 1):
        print(f"\n{'='*60}")
        print(f"TESTE #{i}")
        print(f"TEXTO:\n{text}")
        print("-" * 60)
        
        start_t = time.time()
        result = pipeline.process(text)
        total_time += (time.time() - start_t)
        
        print("RESULTADOS ESTRUTURADOS:")
        print(json.dumps(result["structured"], indent=4, ensure_ascii=False))
        print("="*60)
        
    print(f"\nTestes concluídos. Tempo total de inferência: {total_time:.2f}s")

if __name__ == "__main__":
    run_batch_tests()
