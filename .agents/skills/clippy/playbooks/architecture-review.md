### Architecture review

**You own the report. Find where depth pays off, draw it, and pick one.**

Surface architectural friction and propose **deepening opportunities**: refactors that turn shallow modules into deep ones. The aim is testability and AI-navigability. Use the terms in [../references/design-vocabulary.md](../references/design-vocabulary.md) exactly. The project's domain glossary (`CONTEXT.md`) names good seams. ADRs in `docs/adr/` record decisions not to re-litigate.

1. Scope before you scan. If the user named a module, subsystem, or pain point, take it. Otherwise walk back a good stretch of `git log --oneline` to find the hot spots, the files and areas that keep coming up, and let those pull your attention first. Deepening pays off by easing future change, so recently changed code weighs more. If changes are scattered with no clear hot spot, widen the net.
2. Read `CONTEXT.md` and any ADRs in the area first.
3. Walk the scoped code organically. If the scope contains separate areas large enough to inspect concurrently, assign those areas to subagents in one batch ([**principle-delegate-for-efficiency**](../../principle-delegate-for-efficiency/SKILL.md)). Inspect a narrow or tightly coupled area yourself. Use these questions to find friction rather than following rigid heuristics:
   - Where does understanding one concept require bouncing between many small modules?
   - Where are modules **shallow**, with an interface nearly as complex as the implementation?
   - Where have pure functions been extracted just for testability, while the real bugs hide in how they're called (no **locality**)?
   - Where do tightly coupled modules leak across their seams?
   - Which parts are untested, or hard to test through their current interface?
4. Apply the deletion test to every suspected shallow module ([**principle-deep-modules**](../../principle-deep-modules/SKILL.md)). Keep candidates where deleting it would concentrate complexity, not just move it. Classify each candidate's dependencies ([**principle-two-adapters-make-a-seam**](../../principle-two-adapters-make-a-seam/SKILL.md)) and name how tests would change ([**principle-the-interface-is-the-test-surface**](../../principle-the-interface-is-the-test-surface/SKILL.md)).

   For candidates that add a component or make a major architecture change, run [STRIDE threat modeling](../references/stride.md) before ranking them. Include the findings, required mitigations, and remaining risks on the candidate card.
5. Build the report with the [**html-page**](../../html-page/SKILL.md) skill. Follow [../references/architecture-report.md](../references/architecture-report.md) for what goes on it. Each candidate card has:
   - **Files**: the files and modules involved.
   - **Problem**: why the current architecture causes friction.
   - **Solution**: plain English description of what would change.
   - **Benefits**: in terms of locality and leverage, and how tests would improve.
   - **Before / After diagram**: side by side, illustrating the shallowness and the deepening.
   - **Recommendation strength**: `Strong`, `Worth exploring`, or `Speculative`, rendered as a badge.

   Use `CONTEXT.md` vocabulary for the domain. If `CONTEXT.md` defines "Order," say "the Order intake module," not "the FooBarHandler" or "the Order service." Surface a candidate that contradicts an ADR only when the friction warrants reopening it, and mark it in the card ("contradicts ADR-0007, but worth reopening because…").
6. End the report with a **Top recommendation**: which candidate to tackle first and why.
7. Deliver the report per **html-page**. Do not propose interfaces in this playbook. When the user picks a candidate, run the Refactor playbook (`refactor.md`) on it, which applies [**principle-design-it-twice**](../../principle-design-it-twice/SKILL.md).

**Reply:** where the report was delivered, the top recommendation in one or two sentences, and that picking a candidate starts the Refactor playbook.
