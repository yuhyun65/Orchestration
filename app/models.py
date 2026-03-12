from datetime import datetime

from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


class OrchestrationSpec(db.Model):
    __tablename__ = "orchestration_specs"

    id = db.Column(db.Integer, primary_key=True)
    project_name = db.Column(db.String(255), nullable=False)
    repo = db.Column(db.String(255), nullable=False)
    branch = db.Column(db.String(128), nullable=False)

    intake_goal = db.Column(db.Text, nullable=False)
    intake_constraints = db.Column(db.Text, nullable=False)
    intake_success = db.Column(db.Text, nullable=False)

    planner_categories = db.Column(db.Text, nullable=False)
    planner_breakdown = db.Column(db.Text, nullable=False)

    tools_read = db.Column(db.Text, nullable=False)
    tools_write = db.Column(db.Text, nullable=False)
    tools_execute = db.Column(db.Text, nullable=False)

    runtime_environment = db.Column(db.Text, nullable=False)
    runtime_limits = db.Column(db.Text, nullable=False)

    memory_policy = db.Column(db.Text, nullable=False)
    governance_policy = db.Column(db.Text, nullable=False)

    evaluation_kpis = db.Column(db.Text, nullable=False)
    evaluation_cycle = db.Column(db.Text, nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    generated_docs = db.relationship(
        "GeneratedDocument",
        back_populates="spec",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class GeneratedDocument(db.Model):
    __tablename__ = "generated_docs"

    id = db.Column(db.Integer, primary_key=True)
    spec_id = db.Column(db.Integer, db.ForeignKey("orchestration_specs.id"), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    spec = db.relationship("OrchestrationSpec", back_populates="generated_docs")
