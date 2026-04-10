# question_generator.py

def generate_hr_questions(text):
    return [
        "Tell me about yourself.",
        "What are your strengths and weaknesses?",
        "Why should we hire you?",
        "Where do you see yourself in 5 years?",
        "Why do you want to work with our company?",
        "How do you prioritize your work when you have multiple tasks?",
        "What are your long-term career goals?",
        "What are your salary expectations?",
        "Describe a time when you overcame a challenge.",
        "How do you handle conflict with team members?",
    ]


def generate_technical_questions(text):
    text = text or ""
    questions = []
    lower = text.lower()

    # Python-related
    if "python" in lower:
        questions.extend([
            "Explain the difference between a list and a tuple in Python.",
            "What is a Python decorator?",
            "How do you manage dependencies in a Python project?",
            "What is the difference between shallow copy and deep copy in Python?"
        ])
    
    # SQL-related
    if "sql" in lower:
        questions.extend([
            "What is normalization in SQL?",
            "Explain the difference between WHERE and HAVING.",
            "How would you optimize a slow SQL query?",
            "What are indexes in SQL and how do they improve performance?"
        ])
    
    # Machine Learning
    if "machine learning" in lower or "ml " in lower:
        questions.extend([
            "What is overfitting and how do you prevent it?",
            "Explain the bias-variance tradeoff.",
            "What are the differences between supervised and unsupervised learning?",
            "Explain cross-validation and why it is important."
        ])
    
    # Data Science
    if "pandas" in lower or "numpy" in lower or "statistics" in lower:
        questions.extend([
            "How do you handle missing data in Pandas?",
            "What is the difference between NumPy arrays and Python lists?",
            "Explain p-value and its significance in hypothesis testing.",
            "How would you visualize multivariate data effectively?"
        ])
    
    # Web Development
    if "html" in lower or "css" in lower or "javascript" in lower or "react" in lower:
        questions.extend([
            "What is the difference between HTML and XHTML?",
            "How does CSS Flexbox differ from CSS Grid?",
            "What is the Virtual DOM in React?",
            "Explain the difference between synchronous and asynchronous JavaScript."
        ])
    
    if "node.js" in lower or "express" in lower:
        questions.extend([
            "What is middleware in Express.js?",
            "How does Node.js handle asynchronous operations?",
            "Explain the event-driven architecture of Node.js.",
            "What is the difference between callbacks, promises, and async/await?"
        ])
    
    if "mongodb" in lower:
        questions.extend([
            "What are the advantages of using MongoDB over SQL databases?",
            "Explain the concept of sharding in MongoDB.",
            "What is BSON in MongoDB?"
        ])
    
    # AI Engineer
    if "deep learning" in lower or "tensorflow" in lower or "keras" in lower or "pytorch" in lower:
        questions.extend([
            "What is the difference between TensorFlow and PyTorch?",
            "Explain backpropagation in neural networks.",
            "What are activation functions and why are they important?",
            "How do you prevent vanishing gradient problems?"
        ])
    
    if "nlp" in lower:
        questions.extend([
            "What is tokenization in NLP?",
            "Explain the concept of word embeddings.",
            "What is the difference between stemming and lemmatization?",
            "Explain attention mechanism in transformer models."
        ])
    
    if "computer vision" in lower:
        questions.extend([
            "What is convolution in CNNs?",
            "Explain transfer learning in computer vision tasks.",
            "What is image augmentation and why is it important?"
        ])
    
    # DevOps Engineer
    if "docker" in lower:
        questions.extend([
            "What is containerization and what are the benefits of Docker?",
            "Explain the difference between Docker image and Docker container.",
            "What is a Dockerfile and what are the key instructions?"
        ])
    
    if "kubernetes" in lower or "k8s" in lower:
        questions.extend([
            "What is Kubernetes and what problems does it solve?",
            "Explain Pods, Services, and Deployments in Kubernetes.",
            "What is the difference between StatefulSet and Deployment?"
        ])
    
    if "terraform" in lower or "infrastructure" in lower:
        questions.extend([
            "What is Infrastructure as Code (IaC) and its benefits?",
            "Explain the difference between Terraform and CloudFormation.",
            "What is a Terraform state file and why is it important?"
        ])
    
    if "ansible" in lower:
        questions.extend([
            "What is Ansible and how does it differ from Puppet/Chef?",
            "Explain what playbooks and roles are in Ansible.",
            "How do you handle sensitive data in Ansible?"
        ])
    
    if "jenkins" in lower or "ci/cd" in lower or "github actions" in lower or "gitlab ci" in lower:
        questions.extend([
            "What is CI/CD and why is it important?",
            "Explain the difference between Continuous Integration and Continuous Deployment.",
            "How would you design a CI/CD pipeline for a microservices application?"
        ])
    
    if "prometheus" in lower or "grafana" in lower or "monitoring" in lower:
        questions.extend([
            "What is monitoring and observability?",
            "Explain the difference between metrics, logs, and traces.",
            "How do you set up alerts in a monitoring system?"
        ])
    
    if "aws" in lower or "azure" in lower or "gcp" in lower:
        questions.extend([
            "What is cloud computing and what are its deployment models?",
            "Explain the difference between IaaS, PaaS, and SaaS.",
            "What are the key services in AWS/Azure/GCP you've used?"
        ])
    
    if "linux" in lower or "unix" in lower or "bash" in lower:
        questions.extend([
            "What is the Linux kernel and what does it do?",
            "Explain the difference between processes and threads.",
            "How do you manage user permissions in Linux?",
            "Explain common Linux commands: grep, sed, awk."
        ])
    
    # Backend Development
    if "rest" in lower or "api" in lower:
        questions.extend([
            "Explain RESTful API design principles.",
            "What is the difference between REST and GraphQL?",
            "How do you handle versioning in APIs?",
            "What are HTTP status codes and which are most common?"
        ])
    
    if "microservices" in lower:
        questions.extend([
            "What are microservices and what are their advantages and disadvantages?",
            "How do you handle communication between microservices?",
            "What is the difference between synchronous and asynchronous messaging?"
        ])
    
    # Frontend Development
    if "vue" in lower or "angular" in lower or "svelte" in lower:
        questions.extend([
            "What are the main differences between Vue, Angular, and React?",
            "Explain component lifecycle in your preferred framework.",
            "How do you handle state management?"
        ])
    
    if "testing" in lower or "jest" in lower or "pytest" in lower:
        questions.extend([
            "What are the differences between unit, integration, and e2e testing?",
            "Explain test-driven development (TDD).",
            "How do you write testable code?",
            "What is mocking and why is it important in testing?"
        ])
    
    if "cypress" in lower or "selenium" in lower:
        questions.extend([
            "What is the difference between Cypress and Selenium?",
            "How do you handle asynchronous operations in automated tests?",
            "Explain the page object model in test automation."
        ])
    
    # Mobile Development
    if "swift" in lower or "kotlin" in lower or "flutter" in lower or "react native" in lower:
        questions.extend([
            "What is the difference between native and cross-platform development?",
            "Explain the mobile app development lifecycle.",
            "How do you optimize mobile app performance?",
            "What are the key considerations for mobile UI design?"
        ])
    
    # Security
    if "cybersecurity" in lower or "security" in lower:
        questions.extend([
            "What is the difference between authentication and authorization?",
            "Explain common security vulnerabilities (OWASP Top 10).",
            "What is encryption and what are symmetric vs asymmetric encryption?",
            "How do you prevent SQL injection attacks?"
        ])
    
    if "penetration testing" in lower or "hacking" in lower:
        questions.extend([
            "What is the difference between penetration testing and vulnerability scanning?",
            "Explain the phases of penetration testing.",
            "What tools do you use for penetration testing?"
        ])
    
    # Database
    if "database" in lower or "postgresql" in lower or "oracle" in lower:
        questions.extend([
            "Explain ACID properties in databases.",
            "What is the difference between INNER JOIN and LEFT JOIN?",
            "How do you optimize database performance?",
            "Explain the concept of transactions."
        ])
    
    if "nosql" in lower or "cassandra" in lower or "neo4j" in lower:
        questions.extend([
            "What are the advantages of NoSQL databases?",
            "Explain horizontal vs vertical scaling.",
            "What is eventual consistency?"
        ])
    
    # Big Data
    if "hadoop" in lower or "spark" in lower:
        questions.extend([
            "What is the difference between Hadoop and Spark?",
            "Explain RDDs in Apache Spark.",
            "How does Hadoop handle fault tolerance?",
            "What is MapReduce and how does it work?"
        ])
    
    if "kafka" in lower:
        questions.extend([
            "What is Apache Kafka and what is it used for?",
            "Explain topics, partitions, and consumers in Kafka.",
            "How does Kafka ensure message delivery?"
        ])
    
    if "etl" in lower:
        questions.extend([
            "Explain the ETL process with an example.",
            "What are the challenges in data pipeline development?",
            "How do you ensure data quality in ETL?"
        ])
    
    # Data Analysis & BI
    if "tableau" in lower or "powerbi" in lower or "looker" in lower:
        questions.extend([
            "How do you design effective dashboards?",
            "What is the difference between dashboards and reports?",
            "Explain data visualization best practices."
        ])
    
    if "data analysis" in lower or "analytics" in lower:
        questions.extend([
            "What is the difference between descriptive and prescriptive analytics?",
            "How do you identify and handle outliers?",
            "Explain correlation vs causation."
        ])
    
    # Civil Engineer
    if "autocad" in lower or "staad" in lower or "revit" in lower or "structural" in lower:
        questions.extend([
            "What is the difference between AutoCAD and Revit?",
            "How does STAAD Pro help in structural analysis?",
            "Explain the importance of load calculations in structural analysis.",
            "What is BIM and its advantages?"
        ])
    
    if "surveying" in lower:
        questions.extend([
            "What are the different types of surveying techniques?",
            "Explain GPS surveying and total stations.",
            "What is the importance of leveling in surveying?"
        ])
    
    # Computer Engineer
    if "c++" in lower or "java" in lower:
        questions.extend([
            "What is the difference between C and C++?",
            "Explain the concept of inheritance in Java.",
            "What are pointers and how are they used in C/C++?",
            "Explain polymorphism and its types."
        ])
    
    if "computer networks" in lower:
        questions.extend([
            "Explain the OSI model and its layers.",
            "What is the difference between TCP and UDP?",
            "How does DNS work?",
            "Explain IP addressing and subnetting."
        ])
    
    if "operating systems" in lower:
        questions.extend([
            "What is the difference between process and thread?",
            "Explain page replacement algorithms.",
            "What is deadlock and how do you prevent it?",
            "Explain virtual memory."
        ])
    
    # Game Development
    if "unity" in lower or "unreal" in lower:
        questions.extend([
            "What is the difference between Unity and Unreal Engine?",
            "Explain game loops and frame rates.",
            "How do you optimize game performance?",
            "What is the difference between 2D and 3D game development?"
        ])
    
    # UX/UI Design
    if "ui/ux" in lower or "design" in lower or "figma" in lower:
        questions.extend([
            "Explain the UX design process.",
            "What is the difference between UX and UI design?",
            "How do you approach user research?",
            "What are design systems and their benefits?"
        ])
    
    # Business Analysis
    if "business analysis" in lower or "requirements" in lower:
        questions.extend([
            "What is business analysis and its importance?",
            "How do you gather and document requirements?",
            "Explain the difference between functional and non-functional requirements.",
            "What is stakeholder analysis?"
        ])
    
    # Blockchain
    if "blockchain" in lower or "solidity" in lower or "ethereum" in lower:
        questions.extend([
            "What is blockchain and how does it work?",
            "Explain smart contracts and their use cases.",
            "What is the difference between Bitcoin and Ethereum?",
            "Explain consensus mechanisms: PoW vs PoS."
        ])
    
    # Electronics
    if "circuit" in lower or "pcb" in lower:
        questions.extend([
            "Explain the PCB design process.",
            "What are the different layers in a PCB?",
            "How do you reduce EMI in circuit design?"
        ])
    
    if "matlab" in lower:
        questions.extend([
            "How is MATLAB used in control systems?",
            "Explain Simulink and its applications.",
            "What are the advantages of MATLAB for scientific computing?"
        ])
    
    if "microcontroller" in lower or "arduino" in lower:
        questions.extend([
            "What is the difference between a microcontroller and a microprocessor?",
            "How do you program an Arduino board?",
            "Explain GPIO pins and their usage.",
            "What is PWM and how is it used?"
        ])
    
    if "power systems" in lower:
        questions.extend([
            "What is the difference between AC and DC power systems?",
            "Explain transformers and their working principle.",
            "What is power factor and why is it important?"
        ])
    
    if "control systems" in lower:
        questions.extend([
            "Explain the concept of feedback in control systems.",
            "What is PID control and its applications?",
            "Explain stability and steady-state error in control systems."
        ])
    
    # Agile & Project Management
    if "agile" in lower or "scrum" in lower:
        questions.extend([
            "What is Agile methodology and its benefits?",
            "Explain the Scrum framework and its roles.",
            "What is the difference between Waterfall and Agile?"
        ])
    
    # Fallback if no matches
    if not questions:
        questions.append("Describe a technical challenge you recently solved.")
        questions.append("How do you stay updated with the latest technologies?")

    # Limit to 8 questions
    return questions[:8]