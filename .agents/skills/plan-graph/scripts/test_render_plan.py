import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import render_plan  # noqa: E402

SCRIPT = pathlib.Path(__file__).resolve().parent / "render_plan.py"


def plan(*nodes, **extra):
    return {"id": "checkout-v2", "title": "Checkout v2", "nodes": list(nodes), **extra}


def node(node_id, *deps, **extra):
    return {"id": node_id, "title": f"Step {node_id}", "depends_on": list(deps), **extra}


class LayoutTest(unittest.TestCase):
    def test_column_is_longest_dependency_chain(self):
        pos = render_plan.layout([node("a"), node("b", "a"), node("c", "a", "b"), node("d")])
        self.assertEqual(pos["a"][0], 0)
        self.assertEqual(pos["d"][0], 0)
        self.assertEqual(pos["b"][0], 1)
        self.assertEqual(pos["c"][0], 2)

    def test_rows_follow_parents(self):
        nodes = [node("a"), node("b"), node("y", "b"), node("x", "a")]
        pos = render_plan.layout(nodes)
        self.assertLess(pos["x"][1], pos["y"][1])

    def test_cycle_is_rejected(self):
        with self.assertRaises(render_plan.PlanError) as caught:
            render_plan.render(plan(node("a", "b"), node("b", "a"), node("c")))
        self.assertIn("cycle among: a, b", caught.exception.problems[0])


class ValidateTest(unittest.TestCase):
    def test_reports_every_problem(self):
        bad = plan(node("a", "missing"), node("a"), {"id": "c", "title": "C", "kind": "epic"})
        with self.assertRaises(render_plan.PlanError) as caught:
            render_plan.render(bad)
        problems = "\n".join(caught.exception.problems)
        self.assertIn("node a appears more than once", problems)
        self.assertIn("node c kind must be one of", problems)

    def test_unknown_dependency(self):
        with self.assertRaises(render_plan.PlanError) as caught:
            render_plan.render(plan(node("a", "zz")))
        self.assertIn("node a depends on unknown node zz", caught.exception.problems)


class StateTest(unittest.TestCase):
    def test_ready_waiting_and_draft(self):
        nodes = [
            node("A-1", url="https://linear.app/x/issue/A-1", status="completed"),
            node("A-2", "A-1", url="https://linear.app/x/issue/A-2", status="unstarted"),
            node("A-3", "A-2", url="https://linear.app/x/issue/A-3", status="backlog"),
            node("A-4", "A-2", url="https://linear.app/x/issue/A-4", status="started"),
            node("n5", "A-3"),
        ]
        self.assertEqual(
            render_plan.states(nodes),
            {"A-1": "done", "A-2": "ready", "A-3": "waiting", "A-4": "active", "n5": "draft"},
        )

    def test_canceled_dependency_does_not_block(self):
        nodes = [
            node("A-1", url="u1", status="canceled"),
            node("A-2", "A-1", url="u2", status="todo"),
        ]
        self.assertEqual(render_plan.states(nodes)["A-2"], "ready")

    def test_external_node_is_marked(self):
        body = render_plan.render(plan(node("OPS-9", kind="external", url="u9", status="started"), node("n1", "OPS-9")))
        self.assertIn("pf-node pf-active pf-external", body)


class RenderTest(unittest.TestCase):
    def test_linked_nodes_and_escaping(self):
        body = render_plan.render(
            plan(
                node("A-1", title="<b>Ship</b>", url="https://linear.app/x/issue/A-1?a=1&b=2"),
                node("n2", "A-1"),
                problem="Slow & flaky",
                out_of_scope=["Rewrite payments"],
            )
        )
        self.assertIn('href="https://linear.app/x/issue/A-1?a=1&amp;b=2"', body)
        self.assertIn("&lt;b&gt;Ship&lt;/b&gt;", body)
        self.assertIn("Slow &amp; flaky", body)
        self.assertIn('<div class="pf-node pf-draft"', body)
        self.assertIn("Rewrite payments", body)
        self.assertEqual(body.count('class="pf-edge'), 1)
        self.assertNotRegex(body.lower(), r"<(!doctype|html|head|body)\b")

    def test_cli_writes_file_and_fails_on_bad_plan(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = pathlib.Path(tmp, "plan.json")
            good.write_text(json.dumps(plan(node("a"), node("b", "a"))))
            out = pathlib.Path(tmp, "content.html")
            result = subprocess.run([sys.executable, SCRIPT, good, out], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("pf-graph", out.read_text())

            bad = pathlib.Path(tmp, "bad.json")
            bad.write_text(json.dumps(plan(node("a", "a"))))
            result = subprocess.run([sys.executable, SCRIPT, bad], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("depends on itself", result.stderr)



class TraceTest(unittest.TestCase):
    def test_kind_is_optional_and_focus_is_marked(self):
        body = render_plan.render(
            plan(node("A-1", url="u1"), node("A-2", "A-1", url="u2"), focus="A-2", not_drawn=["A-9"])
        )
        self.assertIn('<div class="pf-node pf-waiting pf-focus"', body)
        self.assertIn('<span class="pf-foot">Ready</span>', body)
        self.assertIn("Started from A-2", body)
        self.assertIn("Connected but not drawn: A-9", body)

    def test_unknown_focus_is_rejected(self):
        with self.assertRaises(render_plan.PlanError) as caught:
            render_plan.render(plan(node("A-1"), focus="A-7"))
        self.assertIn("focus 'A-7' is not a node id", caught.exception.problems)


class RootTest(unittest.TestCase):
    def test_root_is_a_header_link_not_a_node(self):
        body = render_plan.render(
            plan(
                node("A-2", url="u2"),
                root={"id": "A-1", "url": "https://linear.app/x/issue/A-1"},
                end_state=["No job type dispatches through Redis"],
            )
        )
        self.assertIn('href="https://linear.app/x/issue/A-1"', body)
        self.assertIn("root ticket A-1", body)
        self.assertNotIn('<span class="pf-key">A-1</span>', body)
        self.assertIn("<li>No job type dispatches through Redis</li>", body)

    def test_root_listed_as_a_node_is_rejected(self):
        with self.assertRaises(render_plan.PlanError) as caught:
            render_plan.render(plan(node("A-1", url="u1"), root={"id": "A-1", "url": "u1"}))
        self.assertIn("root A-1 is also a node", caught.exception.problems[0])


class DetailTest(unittest.TestCase):
    def test_each_node_has_a_detail_with_full_title_and_link(self):
        long_title = "Let PUT /config save base-config pins and platform release overrides in one request"
        body = render_plan.render(
            plan(
                node("A-1", title=long_title, url="https://linear.app/x/issue/A-1", done_when="PUT returns 200"),
                node("A-2", "A-1", url="https://linear.app/x/issue/A-2"),
                node("n3", "A-2"),
                focus="A-2",
            )
        )
        self.assertEqual(body.count('<section class="pf-detail"'), 3)
        self.assertIn(f'<p class="pf-detail-title">{long_title}</p>', body)
        self.assertIn("<strong>Done when:</strong> PUT returns 200", body)
        self.assertIn('Open A-1 ↗</a>', body)
        self.assertIn("<code>A-1</code> " + long_title, body)
        self.assertIn("Draft. No ticket yet.", body)
        self.assertIn('class="pf-details" data-focus="1"', body)
        self.assertIn("<script>", body)

    def test_a_click_on_a_node_never_leaves_the_page(self):
        body = render_plan.render(plan(node("A-1", url="https://linear.app/x/issue/A-1")))
        self.assertNotIn("<a class=\"pf-node", body)
        self.assertIn('<div class="pf-node pf-ready" style="left:', body)
        self.assertIn('tabindex="0" role="button"', body)
        self.assertEqual(body.count('href="https://linear.app/x/issue/A-1"'), 1)
        self.assertIn('href="https://linear.app/x/issue/A-1" target="_blank" rel="noopener noreferrer">Open A-1', body)

    def test_details_read_without_the_script(self):
        body = render_plan.render(plan(node("A-1", url="u1"), node("A-2", "A-1", url="u2")))
        self.assertIn('<div class="pf-details" aria-live="polite">', body)
        self.assertIn('<section class="pf-detail" data-pf="0">', body)
        self.assertIn('<p class="pf-hint" hidden>', body)


if __name__ == "__main__":
    unittest.main()
