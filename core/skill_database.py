# skill_database.py

# Skill Ontology with canonical names and aliases
SKILL_ONTOLOGY = {
    "python": {"canonical": "Python", "aliases": ["python", "py", "python3"]},
    "machine_learning": {"canonical": "Machine Learning", "aliases": ["ml", "machine learning", "statistical learning", "predictive modeling"]},
    "deep_learning": {"canonical": "Deep Learning", "aliases": ["dl", "deep learning", "neural networks", "cnn", "rnn", "transformers"]},
    "pandas": {"canonical": "Pandas", "aliases": ["pandas", "pd"]},
    "numpy": {"canonical": "NumPy", "aliases": ["numpy", "np"]},
    "statistics": {"canonical": "Statistics", "aliases": ["statistics", "stats", "statistical analysis", "probability"]},
    "sql": {"canonical": "SQL", "aliases": ["sql", "mysql", "postgresql", "sqlite", "t-sql", "pl/sql"]},
    "data_visualization": {"canonical": "Data Visualization", "aliases": ["data visualization", "dataviz", "matplotlib", "seaborn", "plotly", "tableau", "powerbi"]},
    "scikit_learn": {"canonical": "Scikit-learn", "aliases": ["scikit-learn", "sklearn", "sci-kit learn"]},
    "data_cleaning": {"canonical": "Data Cleaning", "aliases": ["data cleaning", "data preprocessing", "data wrangling", "data munging"]},
    "html": {"canonical": "HTML", "aliases": ["html", "html5"]},
    "css": {"canonical": "CSS", "aliases": ["css", "css3", "sass", "scss", "less"]},
    "javascript": {"canonical": "JavaScript", "aliases": ["javascript", "js", "ecmascript", "es6"]},
    "react": {"canonical": "React", "aliases": ["react", "react.js", "reactjs", "next.js", "nextjs"]},
    "node_js": {"canonical": "Node.js", "aliases": ["node.js", "nodejs", "node"]},
    "mongodb": {"canonical": "MongoDB", "aliases": ["mongodb", "mongo", "nosql"]},
    "git": {"canonical": "Git", "aliases": ["git", "github", "gitlab", "bitbucket"]},
    "bootstrap": {"canonical": "Bootstrap", "aliases": ["bootstrap", "bootstrap4", "bootstrap5"]},
    "responsive_design": {"canonical": "Responsive Design", "aliases": ["responsive design", "mobile-first", "media queries"]},
    "rest_apis": {"canonical": "REST APIs", "aliases": ["rest", "restful", "rest api", "rest apis", "json api"]},
    "tensorflow": {"canonical": "TensorFlow", "aliases": ["tensorflow", "tf"]},
    "keras": {"canonical": "Keras", "aliases": ["keras"]},
    "pytorch": {"canonical": "PyTorch", "aliases": ["pytorch", "torch"]},
    "nlp": {"canonical": "NLP", "aliases": ["nlp", "natural language processing", "text mining", "linguistics"]},
    "computer_vision": {"canonical": "Computer Vision", "aliases": ["computer vision", "cv", "image processing", "opencv"]},
    "model_deployment": {"canonical": "Model Deployment", "aliases": ["model deployment", "serving", "flask", "fastapi", "docker", "kubernetes", "aws", "azure", "gcp"]},
    "mlops": {"canonical": "MLOps", "aliases": ["mlops", "model monitoring", "ml flow", "dvc"]},
    "express": {"canonical": "Express", "aliases": ["express", "express.js", "expressjs"]},
    "typescript": {"canonical": "TypeScript", "aliases": ["typescript", "ts"]},
    "autocad": {"canonical": "AutoCAD", "aliases": ["autocad"]},
    "staad_pro": {"canonical": "STAAD Pro", "aliases": ["staad pro", "staad"]},
    "revit": {"canonical": "Revit", "aliases": ["revit"]},
    "structural_analysis": {"canonical": "Structural Analysis", "aliases": ["structural analysis", "load calculation"]},
    "project_management": {"canonical": "Project Management", "aliases": ["project management", "pmp", "agile", "scrum", "kanban"]},
    "construction_materials": {"canonical": "Construction Materials", "aliases": ["construction materials", "concrete", "steel", "timber"]},
    "surveying": {"canonical": "Surveying", "aliases": ["surveying", "gis", "mapping"]},
    "geotechnical_engineering": {"canonical": "Geotechnical Engineering", "aliases": ["geotechnical engineering", "soil mechanics", "foundation design"]},
    "c": {"canonical": "C", "aliases": ["c"]},
    "cpp": {"canonical": "C++", "aliases": ["c++", "cpp"]},
    "java": {"canonical": "Java", "aliases": ["java", "jdk", "jre"]},
    "computer_networks": {"canonical": "Computer Networks", "aliases": ["computer networks", "networking", "tcp/ip", "dns", "http"]},
    "operating_systems": {"canonical": "Operating Systems", "aliases": ["operating systems", "linux", "unix", "windows", "kernel"]},
    "database_management": {"canonical": "Database Management", "aliases": ["database management", "dbms", "rdbms"]},
    "embedded_systems": {"canonical": "Embedded Systems", "aliases": ["embedded systems", "rtos", "arm", "avr"]},
    "hadoop": {"canonical": "Hadoop", "aliases": ["hadoop", "hdfs", "mapreduce"]},
    "spark": {"canonical": "Spark", "aliases": ["spark", "pyspark", "spark sql"]},
    "hive": {"canonical": "Hive", "aliases": ["hive"]},
    "pig": {"canonical": "Pig", "aliases": ["pig"]},
    "kafka": {"canonical": "Kafka", "aliases": ["kafka"]},
    "scala": {"canonical": "Scala", "aliases": ["scala"]},
    "data_warehousing": {"canonical": "Data Warehousing", "aliases": ["data warehousing", "dw", "snowflake", "redshift", "bigquery"]},
    "etl_processes": {"canonical": "ETL Processes", "aliases": ["etl", "extract transform load", "informatica", "talend"]},
    "circuit_design": {"canonical": "Circuit Design", "aliases": ["circuit design", "analog design", "digital design"]},
    "pcb_design": {"canonical": "PCB Design", "aliases": ["pcb design", "altium", "eagle", "kicad"]},
    "matlab": {"canonical": "MATLAB", "aliases": ["matlab"]},
    "microcontrollers": {"canonical": "Microcontrollers", "aliases": ["microcontrollers", "mcu", "stm32", "esp32"]},
    "arduino": {"canonical": "Arduino", "aliases": ["arduino"]},
    "power_systems": {"canonical": "Power Systems", "aliases": ["power systems", "grid", "electrical machines"]},
    "control_systems": {"canonical": "Control Systems", "aliases": ["control systems", "pid", "plc"]},
    "docker": {"canonical": "Docker", "aliases": ["docker", "containerization", "container"]},
    "kubernetes": {"canonical": "Kubernetes", "aliases": ["kubernetes", "k8s", "k8"]},
    "aws": {"canonical": "AWS", "aliases": ["aws", "amazon web services", "ec2", "s3", "lambda", "rds", "dynamodb"]},
    "azure": {"canonical": "Azure", "aliases": ["azure", "microsoft azure", "azure cloud"]},
    "gcp": {"canonical": "GCP", "aliases": ["gcp", "google cloud", "google cloud platform"]},
    "jenkins": {"canonical": "Jenkins", "aliases": ["jenkins", "ci/cd", "continuous integration"]},
    "gitlab_ci": {"canonical": "GitLab CI", "aliases": ["gitlab ci", "gitlab-ci"]},
    "github_actions": {"canonical": "GitHub Actions", "aliases": ["github actions", "actions"]},
    "terraform": {"canonical": "Terraform", "aliases": ["terraform", "infrastructure as code", "iac"]},
    "ansible": {"canonical": "Ansible", "aliases": ["ansible", "configuration management"]},
    "prometheus": {"canonical": "Prometheus", "aliases": ["prometheus", "monitoring"]},
    "grafana": {"canonical": "Grafana", "aliases": ["grafana", "dashboards"]},
    "elk_stack": {"canonical": "ELK Stack", "aliases": ["elk", "elasticsearch", "logstash", "kibana"]},
    "redis": {"canonical": "Redis", "aliases": ["redis", "caching", "in-memory"]},
    "elasticsearch": {"canonical": "Elasticsearch", "aliases": ["elasticsearch", "search", "logging"]},
    "linux": {"canonical": "Linux", "aliases": ["linux", "unix", "ubuntu", "centos", "debian"]},
    "windows_server": {"canonical": "Windows Server", "aliases": ["windows server", "active directory", "ad"]},
    "bash": {"canonical": "Bash", "aliases": ["bash", "shell scripting", "shell"]},
    "microservices": {"canonical": "Microservices", "aliases": ["microservices", "service-oriented architecture"]},
    "grpc": {"canonical": "gRPC", "aliases": ["grpc", "protocol buffers"]},
    "graphql": {"canonical": "GraphQL", "aliases": ["graphql", "apollo"]},
    "vue_js": {"canonical": "Vue.js", "aliases": ["vue", "vue.js", "vuejs"]},
    "angular": {"canonical": "Angular", "aliases": ["angular", "angularjs"]},
    "svelte": {"canonical": "Svelte", "aliases": ["svelte"]},
    "swift": {"canonical": "Swift", "aliases": ["swift", "ios development"]},
    "kotlin": {"canonical": "Kotlin", "aliases": ["kotlin", "android development"]},
    "flutter": {"canonical": "Flutter", "aliases": ["flutter", "dart"]},
    "react_native": {"canonical": "React Native", "aliases": ["react native", "react-native"]},
    "testing": {"canonical": "Testing", "aliases": ["unit testing", "integration testing", "e2e testing", "testing"]},
    "pytest": {"canonical": "Pytest", "aliases": ["pytest", "py.test"]},
    "junit": {"canonical": "JUnit", "aliases": ["junit", "testng"]},
    "jest": {"canonical": "Jest", "aliases": ["jest", "mocha", "chai"]},
    "selenium": {"canonical": "Selenium", "aliases": ["selenium", "webdriver", "web automation"]},
    "cypress": {"canonical": "Cypress", "aliases": ["cypress", "e2e testing"]},
    "postman": {"canonical": "Postman", "aliases": ["postman", "api testing"]},
    "ui_ux_design": {"canonical": "UI/UX Design", "aliases": ["ui/ux", "ui ux", "user experience", "user interface"]},
    "figma": {"canonical": "Figma", "aliases": ["figma", "design tool"]},
    "adobe_xd": {"canonical": "Adobe XD", "aliases": ["adobe xd", "xd"]},
    "wireframing": {"canonical": "Wireframing", "aliases": ["wireframing", "prototyping"]},
    "usability_testing": {"canonical": "Usability Testing", "aliases": ["usability testing", "user research"]},
    "blockchain": {"canonical": "Blockchain", "aliases": ["blockchain", "distributed ledger"]},
    "solidity": {"canonical": "Solidity", "aliases": ["solidity", "smart contracts"]},
    "ethereum": {"canonical": "Ethereum", "aliases": ["ethereum", "eth"]},
    "web3": {"canonical": "Web3", "aliases": ["web3", "web 3.0", "decentralized"]},
    "cybersecurity": {"canonical": "Cybersecurity", "aliases": ["cybersecurity", "security", "infosec"]},
    "penetration_testing": {"canonical": "Penetration Testing", "aliases": ["penetration testing", "pen testing", "ethical hacking"]},
    "ssl_tls": {"canonical": "SSL/TLS", "aliases": ["ssl", "tls", "https"]},
    "cryptography": {"canonical": "Cryptography", "aliases": ["cryptography", "encryption", "decryption"]},
    "firewall": {"canonical": "Firewall", "aliases": ["firewall", "network security"]},
    "owasp": {"canonical": "OWASP", "aliases": ["owasp", "web security"]},
    "siem": {"canonical": "SIEM", "aliases": ["siem", "security information"]},
    "game_development": {"canonical": "Game Development", "aliases": ["game development", "gamedev", "unity", "unreal"]},
    "unity": {"canonical": "Unity", "aliases": ["unity", "unity 3d"]},
    "unreal_engine": {"canonical": "Unreal Engine", "aliases": ["unreal engine", "unreal", "ue4", "ue5"]},
    "godot": {"canonical": "Godot", "aliases": ["godot", "godot engine"]},
    "agile": {"canonical": "Agile", "aliases": ["agile", "scrum", "kanban", "lean"]},
    "jira": {"canonical": "Jira", "aliases": ["jira"]},
    "confluence": {"canonical": "Confluence", "aliases": ["confluence"]},
    "business_analysis": {"canonical": "Business Analysis", "aliases": ["business analysis", "requirements gathering"]},
    "data_analysis": {"canonical": "Data Analysis", "aliases": ["data analysis", "analytics"]},
    "tableau": {"canonical": "Tableau", "aliases": ["tableau"]},
    "powerbi": {"canonical": "Power BI", "aliases": ["power bi", "powerbi"]},
    "looker": {"canonical": "Looker", "aliases": ["looker"]},
    "qlik": {"canonical": "Qlik", "aliases": ["qlik", "qlikview"]},
    "r_programming": {"canonical": "R Programming", "aliases": ["r", "r programming", "rstudio"]},
    "sas": {"canonical": "SAS", "aliases": ["sas"]},
    "oracle": {"canonical": "Oracle", "aliases": ["oracle", "oracle database", "pl/sql"]},
    "cassandra": {"canonical": "Cassandra", "aliases": ["cassandra", "apache cassandra"]},
    "couchdb": {"canonical": "CouchDB", "aliases": ["couchdb"]},
    "neo4j": {"canonical": "Neo4j", "aliases": ["neo4j", "graph database"]},
    "rabbitmq": {"canonical": "RabbitMQ", "aliases": ["rabbitmq", "message queue"]},
    "apache_mq": {"canonical": "Apache MQ", "aliases": ["apache mq", "activemq"]},
    "jenkins_pipeline": {"canonical": "Jenkins Pipeline", "aliases": ["jenkins pipeline", "declarative pipeline"]},
    "docker_compose": {"canonical": "Docker Compose", "aliases": ["docker compose", "docker-compose"]},
    "nginx": {"canonical": "Nginx", "aliases": ["nginx", "reverse proxy"]},
    "apache": {"canonical": "Apache", "aliases": ["apache", "apache httpd"]},
    "git_flow": {"canonical": "Git Flow", "aliases": ["git flow", "gitflow"]},
    "code_review": {"canonical": "Code Review", "aliases": ["code review", "peer review"]},
    "refactoring": {"canonical": "Refactoring", "aliases": ["refactoring", "code refactoring"]},
    "design_patterns": {"canonical": "Design Patterns", "aliases": ["design patterns", "architectural patterns"]},
    "rest": {"canonical": "REST", "aliases": ["rest", "restful api"]},
    "soap": {"canonical": "SOAP", "aliases": ["soap", "web services"]},
    "websockets": {"canonical": "WebSockets", "aliases": ["websocket", "websockets", "real-time"]},
    "oauth": {"canonical": "OAuth", "aliases": ["oauth", "oauth2", "authentication"]},
    "jwt": {"canonical": "JWT", "aliases": ["jwt", "json web token"]},
}

# Job roles with weighted skills
JOB_ROLES = {
    "Data Scientist": {
        "core_skills": ["python", "machine_learning", "statistics", "sql"],
        "secondary_skills": ["pandas", "numpy", "data_visualization", "scikit_learn", "data_cleaning", "tableau", "powerbi"]
    },
    "Web Developer": {
        "core_skills": ["html", "css", "javascript", "react"],
        "secondary_skills": ["node_js", "mongodb", "git", "bootstrap", "responsive_design", "rest_apis"]
    },
    "AI Engineer": {
        "core_skills": ["python", "deep_learning", "nlp", "computer_vision"],
        "secondary_skills": ["tensorflow", "keras", "pytorch", "model_deployment", "mlops", "git"]
    },
    "Full Stack Developer": {
        "core_skills": ["javascript", "react", "node_js", "sql"],
        "secondary_skills": ["html", "css", "express", "mongodb", "rest_apis", "git", "typescript"]
    },
    "Civil Engineer": {
        "core_skills": ["autocad", "structural_analysis", "project_management"],
        "secondary_skills": ["staad_pro", "revit", "construction_materials", "surveying", "geotechnical_engineering"]
    },
    "Computer Engineer": {
        "core_skills": ["cpp", "python", "computer_networks", "operating_systems"],
        "secondary_skills": ["c", "java", "database_management", "embedded_systems", "git"]
    },
    "Big Data Engineer": {
        "core_skills": ["hadoop", "spark", "sql", "data_warehousing"],
        "secondary_skills": ["hive", "pig", "kafka", "python", "scala", "etl_processes"]
    },
    "Electronics and Electrical Engineer": {
        "core_skills": ["circuit_design", "embedded_systems", "matlab"],
        "secondary_skills": ["pcb_design", "microcontrollers", "arduino", "power_systems", "control_systems"]
    },
    "DevOps Engineer": {
        "core_skills": ["docker", "kubernetes", "aws", "linux"],
        "secondary_skills": ["terraform", "ansible", "jenkins", "github_actions", "gitlab_ci", "prometheus", "grafana", "bash"]
    },
    "Cloud Architect": {
        "core_skills": ["aws", "azure", "gcp", "cloud architecture"],
        "secondary_skills": ["kubernetes", "docker", "terraform", "microservices", "linux", "networking"]
    },
    "Backend Developer": {
        "core_skills": ["python", "java", "node_js", "sql"],
        "secondary_skills": ["rest_apis", "microservices", "docker", "git", "database_management", "redis"]
    },
    "Frontend Developer": {
        "core_skills": ["html", "css", "javascript", "react"],
        "secondary_skills": ["vue_js", "angular", "svelte", "typescript", "responsive_design", "testing", "jest"]
    },
    "Mobile App Developer": {
        "core_skills": ["swift", "kotlin", "react_native", "flutter"],
        "secondary_skills": ["java", "python", "git", "testing", "ui_ux_design"]
    },
    "QA Engineer": {
        "core_skills": ["testing", "selenium", "sql", "python"],
        "secondary_skills": ["jest", "junit", "cypress", "postman", "automation", "git"]
    },
    "Security Engineer": {
        "core_skills": ["cybersecurity", "linux", "networking", "cryptography"],
        "secondary_skills": ["penetration_testing", "ssl_tls", "firewall", "owasp", "python"]
    },
    "Database Administrator": {
        "core_skills": ["sql", "database_management", "linux", "postgresql"],
        "secondary_skills": ["mongodb", "oracle", "backup", "disaster recovery", "performance tuning"]
    },
    "Network Engineer": {
        "core_skills": ["computer_networks", "linux", "networking", "cisco"],
        "secondary_skills": ["firewall", "routing", "switching", "tcp/ip", "vpn"]
    },
    "Software Architect": {
        "core_skills": ["design_patterns", "microservices", "java", "python"],
        "secondary_skills": ["cloud_architecture", "blockchain", "system design", "scalability"]
    },
    "Site Reliability Engineer": {
        "core_skills": ["linux", "docker", "kubernetes", "monitoring"],
        "secondary_skills": ["terraform", "ansible", "prometheus", "grafana", "incident management"]
    },
    "Blockchain Developer": {
        "core_skills": ["solidity", "ethereum", "web3", "blockchain"],
        "secondary_skills": ["smart contracts", "python", "javascript", "cryptography"]
    },
    "Game Developer": {
        "core_skills": ["game_development", "unity", "unreal_engine", "cpp"],
        "secondary_skills": ["c#", "c++", "python", "physics", "graphics programming"]
    },
    "UX/UI Designer": {
        "core_skills": ["ui_ux_design", "figma", "wireframing", "usability_testing"],
        "secondary_skills": ["adobe_xd", "prototyping", "html", "css", "user research"]
    },
    "Business Analyst": {
        "core_skills": ["business_analysis", "sql", "project_management", "data_analysis"],
        "secondary_skills": ["tableau", "powerbi", "jira", "agile", "communication"]
    },
    "Data Engineer": {
        "core_skills": ["python", "sql", "data_warehousing", "etl_processes"],
        "secondary_skills": ["spark", "hadoop", "kafka", "docker", "aws", "scala"]
    },
    "Solutions Architect": {
        "core_skills": ["cloud_architecture", "system_design", "project_management", "aws"],
        "secondary_skills": ["azure", "gcp", "microservices", "kubernetes", "docker"]
    },
    "DevSecOps Engineer": {
        "core_skills": ["docker", "kubernetes", "cybersecurity", "jenkins"],
        "secondary_skills": ["terraform", "cryptography", "owasp", "linux", "python"]
    },
    "Analytics Engineer": {
        "core_skills": ["sql", "data_analysis", "tableau", "python"],
        "secondary_skills": ["dbt", "power_bi", "looker", "statistics", "data_warehousing"]
    },
    "Systems Administrator": {
        "core_skills": ["linux", "windows_server", "networking", "database_management"],
        "secondary_skills": ["active directory", "backup", "security", "troubleshooting"]
    },
    "Technical Lead": {
        "core_skills": ["python", "system_design", "project_management", "mentoring"],
        "secondary_skills": ["code review", "architecture", "agile", "communication"]
    },
}

# For backward compatibility if needed, but we should refactor usages
job_skills = {role: set(data["core_skills"] + data["secondary_skills"]) for role, data in JOB_ROLES.items()}

