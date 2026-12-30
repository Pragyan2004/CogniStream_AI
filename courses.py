"""Static course catalogue."""

COURSES_DATA = {
    "python": {
        "examples_url": "https://github.com/pallets/flask/tree/main/examples",
        "title": "Python Programming",
        "category": "tech",
        "description": "Master the world's most popular programming language. From basic syntax to advanced AI libraries.",
        "duration": "3 months",
        "level": "Beginner",
        "icon": "🐍",
        "modules": [
            {"title": "Python Basics", "duration": "2 weeks", "video_id": "kqtD5dpn9C8", "external_url": "https://docs.python.org/3/tutorial/index.html"},
            {"title": "Data Structures", "duration": "3 weeks", "video_id": "8hly31xKli0", "external_url": "https://realpython.com/python-data-structures/"},
            {"title": "OOP in Python", "duration": "2 weeks", "video_id": "Ej_02ICOIgs", "external_url": "https://realpython.com/python3-object-oriented-programming/"},
            {"title": "Web Development with Flask", "duration": "3 weeks", "video_id": "Z1RJmh_OqeA", "external_url": "https://flask.palletsprojects.com/en/stable/tutorial/"},
            {"title": "Data Analysis", "duration": "2 weeks", "video_id": "r-uOLxNrNk8", "external_url": "https://pandas.pydata.org/docs/getting_started/index.html"}
        ]
    },
    "webdev": {
        "examples_url": "https://github.com/mdn/learning-area",
        "title": "Web Development",
        "category": "tech",
        "description": "Learn to build modern, responsive websites using HTML, CSS, JavaScript, and professional frameworks.",
        "duration": "4 months",
        "level": "Intermediate",
        "icon": "🌐",
        "modules": [
            {"title": "HTML5 & Semantic Web", "duration": "2 weeks", "video_id": "kUMe1FH4CHE", "external_url": "https://developer.mozilla.org/en-US/docs/Learn/HTML"},
            {"title": "CSS3 & Modern Layouts", "duration": "3 weeks", "video_id": "yfoY53QXEnI", "external_url": "https://developer.mozilla.org/en-US/docs/Learn/CSS"},
            {"title": "JavaScript Fundamentals", "duration": "4 weeks", "video_id": "hdI2bqOjy3c", "external_url": "https://javascript.info/"},
            {"title": "React.js Framework", "duration": "4 weeks", "video_id": "w7ejDZ8SWv8", "external_url": "https://react.dev/learn"},
            {"title": "Backend Integration", "duration": "3 weeks", "video_id": "Oe421EPjeBE", "external_url": "https://nodejs.org/en/learn/getting-started/introduction-to-nodejs"}
        ]
    },
    "ml": {
        "examples_url": "https://github.com/scikit-learn/scikit-learn/tree/main/examples",
        "title": "Machine Learning",
        "category": "tech",
        "description": "Dive deep into the world of Artificial Intelligence and build predictive models using real-world data.",
        "duration": "6 months",
        "level": "Advanced",
        "icon": "🤖",
        "modules": [
            {"title": "Mathematics for ML", "duration": "4 weeks", "video_id": "rSjt1E9WHaQ", "external_url": "https://mml-book.github.io/"},
            {"title": "Supervised Learning", "duration": "5 weeks", "video_id": "7eh4d6sabA0", "external_url": "https://scikit-learn.org/stable/supervised_learning.html"},
            {"title": "Unsupervised Learning", "duration": "4 weeks", "video_id": "4b5d3muPQmA", "external_url": "https://scikit-learn.org/stable/unsupervised_learning.html"},
            {"title": "Deep Learning & Neural Networks", "duration": "6 weeks", "video_id": "aircAruvnKk", "external_url": "https://www.tensorflow.org/tutorials"},
            {"title": "MLOps & Deployment", "duration": "5 weeks", "video_id": "w71RHxAWxaM", "external_url": "https://ml-ops.org/"}
        ]
    },
    "data-science": {
        "examples_url": "https://github.com/mwaskom/seaborn/tree/master/examples",
        "title": "Data Science",
        "category": "tech",
        "description": "Extract insights from complex data and master the tools used by professional data scientists.",
        "duration": "5 months",
        "level": "Intermediate",
        "icon": "📊",
        "modules": [
            {"title": "Statistical Analysis", "duration": "4 weeks", "video_id": "xxpc-HPKN28", "external_url": "https://onlinestatbook.com/2/index.html"},
            {"title": "Data Visualization", "duration": "3 weeks", "video_id": "3Xc3CA655Y4", "external_url": "https://seaborn.pydata.org/tutorial.html"},
            {"title": "SQL & Big Data", "duration": "4 weeks", "video_id": "HXV3zeQKqGY", "external_url": "https://sqlbolt.com/"},
            {"title": "Predictive Modeling", "duration": "5 weeks", "video_id": "zZwunHv3Zog", "external_url": "https://machinelearningmastery.com/predictive-modeling/"},
            {"title": "Data Science Capstone", "duration": "4 weeks", "video_id": "1m3CPP-93RI", "external_url": "https://www.kaggle.com/learn/overview"}
        ]
    },
    "cybersecurity": {
        "examples_url": "https://github.com/OWASP/CheatSheetSeries",
        "title": "Cybersecurity",
        "category": "tech",
        "description": "Protect systems and networks from digital attacks and become an information security expert.",
        "duration": "4 months",
        "level": "Advanced",
        "icon": "🔒",
        "modules": [
            {"title": "Network Security", "duration": "3 weeks", "video_id": "NIRXtMg-0z8", "external_url": "https://en.wikipedia.org/wiki/Network_security"},
            {"title": "Ethical Hacking", "duration": "4 weeks", "video_id": "fNzpcB7ODxQ", "external_url": "https://www.eccouncil.org/cybersecurity-exchange/ethical-hacking/what-is-ethical-hacking/"},
            {"title": "Cryptography", "duration": "3 weeks", "video_id": "jhXCTbFnK8o", "external_url": "https://www.tutorialspoint.com/cryptography/index.htm"},
            {"title": "Incident Response", "duration": "3 weeks", "video_id": "MsGl6lX-YaI", "external_url": "https://csrc.nist.gov/publications/detail/sp/800-61/rev-2/final"},
            {"title": "Cloud Security", "duration": "3 weeks", "video_id": "Ijkvx1u0w6o", "external_url": "https://www.cloudflare.com/learning/cloud/what-is-cloud-security/"}
        ]
    },
    "blockchain": {
        "examples_url": "https://github.com/OpenZeppelin/openzeppelin-contracts",
        "title": "Blockchain Development",
        "category": "tech",
        "description": "Build decentralized applications and master the substrate of the future internet.",
        "duration": "5 months",
        "level": "Advanced",
        "icon": "⛓️",
        "modules": [
            {"title": "Blockchain Fundamentals", "duration": "3 weeks", "video_id": "gyMwXuJrbJQ", "external_url": "https://ethereum.org/en/learn/"},
            {"title": "Smart Contracts (Solidity)", "duration": "5 weeks", "video_id": "M576WGiDBdQ", "external_url": "https://docs.soliditylang.org/"},
            {"title": "Web3 Integration", "duration": "4 weeks", "video_id": "yk7nVp5HTCk", "external_url": "https://docs.ethers.org/v6/"},
            {"title": "DApp Development", "duration": "4 weeks", "video_id": "Wn_Kb3MR_cU", "external_url": "https://hardhat.org/docs"},
            {"title": "Governance & DAOs", "duration": "4 weeks", "video_id": "AhJtmUqhAqg", "external_url": "https://ethereum.org/dao/"}
        ]
    },
    "salesforce": {
        "title": "Salesforce Admin & Developer",
        "category": "tech",
        "description": "Configure, automate and build on the world's most used CRM.",
        "duration": "4 months",
        "level": "Beginner",
        "icon": "☁️",
        "modules": [
            {"title": "Salesforce Administration", "duration": "5 weeks", "video_id": "z9MtcfTNiOs", "external_url": "https://trailhead.salesforce.com/content/learn/trails/force_com_admin_beginner"},
            {"title": "Flow Automation", "duration": "3 weeks", "video_id": "KVs_omNlaxg", "external_url": "https://trailhead.salesforce.com/content/learn/modules/business_process_automation"},
            {"title": "Apex Programming", "duration": "5 weeks", "video_id": "NjQdXoNriV0", "external_url": "https://trailhead.salesforce.com/content/learn/modules/apex_database"},
            {"title": "Lightning Web Components", "duration": "4 weeks", "video_id": "IHezETiVWPo", "external_url": "https://trailhead.salesforce.com/content/learn/trails/build-lightning-web-components"},
        ]
    },
    "sap": {
        "title": "SAP ERP (S/4HANA)",
        "category": "tech",
        "description": "Understand SAP S/4HANA and its most requested modules: finance, materials and ABAP.",
        "duration": "5 months",
        "level": "Intermediate",
        "icon": "🏢",
        "modules": [
            {"title": "S/4HANA Overview", "duration": "1 week", "video_id": "T6keCslui-w", "external_url": "https://learning.sap.com/"},
            {"title": "SAP FICO (Finance & Controlling)", "duration": "6 weeks", "video_id": "8OhZef-Xr4w", "external_url": "https://learning.sap.com/courses"},
            {"title": "SAP MM (Materials Management)", "duration": "6 weeks", "video_id": "X-MOtWsG7xQ", "external_url": "https://learning.sap.com/courses"},
            {"title": "ABAP Programming", "duration": "7 weeks", "video_id": "5Hg4EeKPC3E", "external_url": "https://help.sap.com/docs/abap-cloud"},
        ]
    },
    "genai": {
        "title": "Generative AI & Agents",
        "category": "tech",
        "description": "Build LLM applications with LangChain, LangGraph and retrieval.",
        "duration": "4 months",
        "level": "Intermediate",
        "icon": "✨",
        "modules": [
            {"title": "Generative AI Essentials", "duration": "4 weeks", "video_id": "nJ25yl34Uqw", "external_url": "https://www.promptingguide.ai/"},
            {"title": "LangChain Basics", "duration": "3 weeks", "video_id": "lG7Uxts9SXs", "external_url": "https://docs.langchain.com/"},
            {"title": "Agents with LangGraph", "duration": "4 weeks", "video_id": "jGg_1h0qzaM", "external_url": "https://langchain-ai.github.io/langgraph/"},
            {"title": "Retrieval Augmented Generation", "duration": "4 weeks", "video_id": "sVcwVQRHIc8", "external_url": "https://huggingface.co/learn/llm-course"},
        ]
    },
    "aws": {
        "title": "AWS Cloud Computing",
        "category": "tech",
        "description": "Prepare for the Cloud Practitioner and Solutions Architect skills employers ask for.",
        "duration": "4 months",
        "level": "Beginner",
        "icon": "🛰️",
        "modules": [
            {"title": "Cloud Practitioner", "duration": "6 weeks", "video_id": "NhDYbskXRgc", "external_url": "https://aws.amazon.com/training/digital/"},
            {"title": "Solutions Architect Associate", "duration": "10 weeks", "video_id": "c3Cn4xYfxJY", "external_url": "https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html"},
        ]
    },
    "devops": {
        "title": "DevOps & Containers",
        "category": "tech",
        "description": "Ship software reliably with Docker, Kubernetes and CI/CD.",
        "duration": "4 months",
        "level": "Intermediate",
        "icon": "⚙️",
        "modules": [
            {"title": "Docker", "duration": "3 weeks", "video_id": "3c-iBn73dDE", "external_url": "https://docs.docker.com/get-started/"},
            {"title": "Kubernetes", "duration": "5 weeks", "video_id": "X48VuDVv0do", "external_url": "https://kubernetes.io/docs/tutorials/"},
            {"title": "CI/CD with GitHub Actions", "duration": "3 weeks", "video_id": "Xwpi0ITkL3U", "external_url": "https://docs.github.com/en/actions"},
        ]
    },
    "data-analytics": {
        "title": "Data Analytics",
        "category": "tech",
        "description": "Turn spreadsheets into decisions with Excel, Power BI and Tableau.",
        "duration": "3 months",
        "level": "Beginner",
        "icon": "📈",
        "modules": [
            {"title": "Excel for Analysts", "duration": "4 weeks", "video_id": "Zr0sNpeClV4", "external_url": "https://support.microsoft.com/en-us/excel"},
            {"title": "Power BI", "duration": "4 weeks", "video_id": "FwjaHCVNBWA", "external_url": "https://learn.microsoft.com/en-us/training/powerplatform/power-bi"},
            {"title": "Tableau", "duration": "3 weeks", "video_id": "j8FSP8XuFyk", "external_url": "https://public.tableau.com/app/learn"},
        ]
    },
    "servicenow": {
        "title": "ServiceNow Administration",
        "category": "tech",
        "description": "Run IT service management on the ServiceNow platform.",
        "duration": "3 months",
        "level": "Beginner",
        "icon": "🛠️",
        "modules": [
            {"title": "Platform Administration", "duration": "6 weeks", "video_id": "QxU-JrfA824", "external_url": "https://developer.servicenow.com/dev.do"},
            {"title": "Administration in Practice", "duration": "6 weeks", "video_id": "yhkWP90YnFU", "external_url": "https://developer.servicenow.com/dev.do"},
        ]
    },
    "digital-marketing": {
        "title": "Digital Marketing",
        "category": "non-tech",
        "description": "Plan campaigns, get found on search and grow on social media.",
        "duration": "3 months",
        "level": "Beginner",
        "icon": "📣",
        "modules": [
            {"title": "Marketing Foundations", "duration": "5 weeks", "video_id": "nkNHn0VqVBA", "external_url": "https://skillshop.withgoogle.com/"},
            {"title": "Search Engine Optimisation", "duration": "3 weeks", "video_id": "xsVTqzratPs", "external_url": "https://developers.google.com/search/docs/fundamentals/seo-starter-guide"},
            {"title": "Social Media Marketing", "duration": "3 weeks", "video_id": "ib570roVC6k", "external_url": "https://academy.hubspot.com/"},
        ]
    },
    "uiux": {
        "title": "UI/UX Design",
        "category": "non-tech",
        "description": "Design clear, usable interfaces and prototype them in Figma.",
        "duration": "3 months",
        "level": "Beginner",
        "icon": "🎨",
        "modules": [
            {"title": "Wireframes and Mockups", "duration": "4 weeks", "video_id": "c9Wg6Cb_YlU", "external_url": "https://www.interaction-design.org/literature"},
            {"title": "Figma in Depth", "duration": "6 weeks", "video_id": "jwCmIBJ8Jtc", "external_url": "https://help.figma.com/hc/en-us"},
        ]
    },
    "project-management": {
        "title": "Project Management & Agile",
        "category": "non-tech",
        "description": "Lead projects with classic planning methods, Agile and Scrum.",
        "duration": "3 months",
        "level": "Intermediate",
        "icon": "🗂️",
        "modules": [
            {"title": "Project Management Foundations", "duration": "6 weeks", "video_id": "uWPIsaYpY7U", "external_url": "https://openstax.org/details/books/principles-management"},
            {"title": "Agile and Scrum", "duration": "4 weeks", "video_id": "VFQtSqChlsk", "external_url": "https://scrumguides.org/scrum-guide.html"},
        ]
    },
    "product-management": {
        "title": "Product Management",
        "category": "non-tech",
        "description": "Decide what to build: discovery, roadmaps and launches.",
        "duration": "3 months",
        "level": "Intermediate",
        "icon": "🧭",
        "modules": [
            {"title": "Product Manager Foundations", "duration": "5 weeks", "video_id": "abA-QZzbon0", "external_url": "https://www.atlassian.com/agile/product-management"},
            {"title": "Product Thinking", "duration": "2 weeks", "video_id": "5nAeyqNuZYU", "external_url": "https://www.atlassian.com/agile"},
        ]
    },
    "business-analyst": {
        "title": "Business Analysis",
        "category": "non-tech",
        "description": "Gather requirements and connect business needs to solutions.",
        "duration": "3 months",
        "level": "Beginner",
        "icon": "🔎",
        "modules": [
            {"title": "Business Analyst Basics", "duration": "3 weeks", "video_id": "UBVzucVpG7k", "external_url": "https://www.iiba.org/"},
            {"title": "Business Analyst in Depth", "duration": "8 weeks", "video_id": "CHlHApBxLBk", "external_url": "https://openstax.org/subjects/business"},
        ]
    },
    "finance": {
        "title": "Finance & Accounting",
        "category": "non-tech",
        "description": "Read financial statements and understand how companies fund themselves.",
        "duration": "4 months",
        "level": "Beginner",
        "icon": "💰",
        "modules": [
            {"title": "Financial Accounting", "duration": "10 weeks", "video_id": "eyXKvOrDoqw", "external_url": "https://openstax.org/details/books/principles-financial-accounting"},
            {"title": "Corporate Finance", "duration": "4 weeks", "video_id": "5eGRi66iUfU", "external_url": "https://openstax.org/details/books/principles-finance"},
        ]
    },
    "hr": {
        "title": "Human Resources",
        "category": "non-tech",
        "description": "Hiring, onboarding, performance and people policies.",
        "duration": "2 months",
        "level": "Beginner",
        "icon": "🤝",
        "modules": [
            {"title": "HR Management Crash Course", "duration": "3 weeks", "video_id": "c1npicEPaHw", "external_url": "https://openstax.org/details/books/principles-management"},
            {"title": "HR in Practice", "duration": "3 weeks", "video_id": "MqRhU1DzOOc", "external_url": "https://openstax.org/subjects/business"},
        ]
    },
    "communication": {
        "title": "Communication & Interview Skills",
        "category": "non-tech",
        "description": "Speak with confidence and prepare for job interviews.",
        "duration": "2 months",
        "level": "Beginner",
        "icon": "🗣️",
        "modules": [
            {"title": "Communicating Clearly", "duration": "3 weeks", "video_id": "HAnw168huqA", "external_url": "https://owl.purdue.edu/"},
            {"title": "Interview Preparation", "duration": "3 weeks", "video_id": "CESPpMc1Mb4", "external_url": "https://owl.purdue.edu/"},
        ]
    },
}
