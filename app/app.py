import os
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for

from generator import SpecPayload, generate_documents
from models import GeneratedDocument, OrchestrationSpec, db


BASE_DIR = Path(__file__).resolve().parent
GENERATED_DIR = BASE_DIR / "generated"


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL", "postgresql+psycopg2://orchestration:orchestration@db:5432/orchestration"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.get("/")
    def index():
        specs = OrchestrationSpec.query.order_by(OrchestrationSpec.created_at.desc()).all()
        return render_template("index.html", specs=specs)

    @app.route("/new", methods=["GET", "POST"])
    def new_spec():
        if request.method == "POST":
            data = {k: request.form.get(k, "").strip() for k in request.form.keys()}
            required_fields = [
                "project_name",
                "repo",
                "branch",
                "intake_goal",
                "intake_constraints",
                "intake_success",
                "planner_categories",
                "planner_breakdown",
                "tools_read",
                "tools_write",
                "tools_execute",
                "runtime_environment",
                "runtime_limits",
                "memory_policy",
                "governance_policy",
                "evaluation_kpis",
                "evaluation_cycle",
            ]
            missing = [f for f in required_fields if not data.get(f)]
            if missing:
                flash(f"필수 항목 누락: {', '.join(missing)}", "danger")
                return render_template("new_spec.html", form=data)

            spec = OrchestrationSpec(**{f: data[f] for f in required_fields})
            db.session.add(spec)
            db.session.flush()

            payload = SpecPayload(**{f: data[f] for f in required_fields})
            docs = generate_documents(payload)

            spec_dir = GENERATED_DIR / f"spec-{spec.id}"
            spec_dir.mkdir(parents=True, exist_ok=True)

            for filename, content in docs.items():
                (spec_dir / filename).write_text(content, encoding="utf-8")
                db.session.add(GeneratedDocument(spec_id=spec.id, filename=filename, content=content))

            db.session.commit()
            flash("7계층 agent.md 문서가 생성되었습니다.", "success")
            return redirect(url_for("spec_detail", spec_id=spec.id))

        return render_template("new_spec.html", form={})

    @app.get("/spec/<int:spec_id>")
    def spec_detail(spec_id: int):
        spec = OrchestrationSpec.query.get_or_404(spec_id)
        docs = sorted(spec.generated_docs, key=lambda d: d.filename)
        return render_template("spec_detail.html", spec=spec, docs=docs)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
