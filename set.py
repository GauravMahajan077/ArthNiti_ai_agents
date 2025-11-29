import os

# Define the project structure
structure = {
    "README.md": None,
    "pyproject.toml": None,
    "requirements.txt": None,
    ".env.example": None,
    "docker": ["Dockerfile", "docker-compose.yml"],
    "data": ["users.csv", "transactions.csv", "loans.csv"],
    "reports": [],
    "models": [],
    "scripts": ["generate_fake_data.py", "run_batch.sh"],
    "src": {
        "__init__.py": None,
        "main.py": None,
        "config.py": None,
        "db.py": None,
        "cli.py": None,
        "orchestrator.py": None,
        "processors": ["__init__.py", "ingestion.py", "batch_processor.py", "report_writer.py"],
        "agents": ["__init__.py", "credit_score.py", "risk_agent.py", "loan_agent.py", "notifier.py", "smart_coach.py"],
        "rag": ["__init__.py", "embeddings.py", "faiss_index.py", "retriever.py"],
        "utils": ["__init__.py", "finance.py", "io_helpers.py"],
    },
    "tests": ["test_credit_score.py", "test_loan_selection.py", "test_end_to_end.py"],
    "tools": ["notebook.ipynb"],
}

def create_structure(base_path="."):
    for item, children in structure.items():
        path = os.path.join(base_path, item)
        if isinstance(children, list):
            # Create directory + files
            os.makedirs(path, exist_ok=True)
            for child in children:
                child_path = os.path.join(path, child)
                if not os.path.exists(child_path):
                    with open(child_path, "w") as f:
                        f.write("")
                    print(f"Created file: {child_path}")
        elif isinstance(children, dict):
            # Nested directory
            os.makedirs(path, exist_ok=True)
            for sub_item, sub_children in children.items():
                sub_path = os.path.join(path, sub_item)
                if sub_children is None:
                    if not os.path.exists(sub_path):
                        with open(sub_path, "w") as f:
                            f.write("")
                        print(f"Created file: {sub_path}")
                elif isinstance(sub_children, list):
                    os.makedirs(sub_path, exist_ok=True)
                    for sub_child in sub_children:
                        sub_child_path = os.path.join(sub_path, sub_child)
                        if not os.path.exists(sub_child_path):
                            with open(sub_child_path, "w") as f:
                                f.write("")
                            print(f"Created file: {sub_child_path}")
        else:
            # Single file at root
            if not os.path.exists(path):
                with open(path, "w") as f:
                    f.write("")
                print(f"Created file: {path}")

if __name__ == "__main__":
    create_structure(".")