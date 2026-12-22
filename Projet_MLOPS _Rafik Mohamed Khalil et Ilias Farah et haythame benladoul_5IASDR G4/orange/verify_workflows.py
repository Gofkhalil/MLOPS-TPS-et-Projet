"""Execute the repository's trusted Orange workflows with Qt offscreen."""
import json
import os
from importlib import import_module
from pathlib import Path
from time import monotonic, sleep
from xml.etree import ElementTree

from AnyQt.QtWidgets import QApplication
from AnyQt.QtGui import QFont, QFontDatabase
from orangecanvas.registry import WidgetDescription, WidgetRegistry
from orangewidget.workflow.widgetsscheme import WidgetsScheme

ROOT = Path(__file__).resolve().parents[1]


def verify(path, app):
    registry = WidgetRegistry()
    for node in ElementTree.parse(path).findall("./nodes/node"):
        qualified = node.attrib["qualified_name"]
        if registry.has_widget(qualified):
            continue
        module, name = qualified.rsplit(".", 1)
        widget_type = getattr(import_module(module), name)
        registry.register_widget(WidgetDescription(**widget_type.get_widget_description()))
    scheme = WidgetsScheme()
    errors = []
    with path.open("rb") as source:
        scheme.load_from(source, registry=registry, error_handler=errors.append)
    if errors:
        raise RuntimeError(errors)
    widgets = [scheme.widget_for_node(node) for node in scheme.nodes]
    evaluator = next((w for w in widgets if type(w).__name__ == "OWTestAndScore"), None)
    deadline = monotonic() + 30
    while monotonic() < deadline:
        app.processEvents()
        if evaluator is None and not scheme.signal_manager.has_pending():
            break
        if evaluator and evaluator.test_data is not None and not evaluator.isBlocking():
            model = evaluator.score_table.model
            scores_ready = model.rowCount() >= 2 and all(
                any(model.index(row, col).data() is not None for col in range(1, model.columnCount()))
                for row in range(model.rowCount())
            )
            if scores_ready and not scheme.signal_manager.has_pending():
                break
        sleep(0.03)
    else:
        raise TimeoutError(path.name)
    if any(widget.Error.active for widget in widgets):
        raise RuntimeError([(type(w).__name__, str(w.Error.active)) for w in widgets if w.Error.active])
    inputs = [w for w in widgets if type(w).__name__ == "OWFile"]
    result = {"workflow": path.name, "widgets": len(widgets), "inputs": [len(w.data) for w in inputs]}
    if evaluator:
        if evaluator.resampling != evaluator.TestOnTest:
            raise RuntimeError("Expected a separate chronological validation set")
        model = evaluator.score_table.model
        result["columns"] = [model.horizontalHeaderItem(col).text() for col in range(model.columnCount())]
        result["scores"] = [
            [model.index(row, col).data() for col in range(model.columnCount())]
            for row in range(model.rowCount())
        ]
        evaluator.resize(1200, 570)
        evaluator.show()
        app.processEvents()
        evidence = ROOT / "presentation/public/screenshots" / f"orange-{path.stem}.png"
        if not evaluator.grab().save(str(evidence)):
            raise OSError(f"Could not save widget rendering: {evidence}")
    scheme.clear()
    app.processEvents()
    return result


def main():
    app = QApplication([])
    if app.platformName() == "offscreen" and os.name == "nt":
        font_path = Path(os.environ["WINDIR"]) / "Fonts" / "segoeui.ttf"
        font_id = QFontDatabase.addApplicationFont(str(font_path))
        families = QFontDatabase.applicationFontFamilies(font_id)
        if families:
            app.setFont(QFont(families[0], 10))
    results = []
    for path in sorted((ROOT / "orange/workflows").glob("*.ows")):
        result = verify(path, app)
        print(result, flush=True)
        results.append(result)
    (ROOT / "reports/orange_execution.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
