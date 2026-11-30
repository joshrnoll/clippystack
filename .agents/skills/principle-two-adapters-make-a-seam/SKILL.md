---
name: principle-two-adapters-make-a-seam
description: "Apply when deciding where a seam goes, whether to add a port, or how to test a module across its dependencies."
disable-model-invocation: true
metadata:
  principle-group: "Design"
  principle-when: "Deciding where a seam goes or whether to add a port."
  principle-rule: "Classify the dependencies, and only introduce a seam that something actually varies across."
---

# Two Adapters Make a Seam

One adapter means a hypothetical seam. Two adapters means a real one. Don't introduce a seam or port unless something actually varies across it, typically production and test. A single-adapter seam is just indirection.

Classify the module's dependencies first. The category decides how the module is tested across its seam.

1. **In-process.** Pure computation, in-memory state, no I/O. Always deepenable. Merge the modules and test through the new interface directly. No adapter.
2. **Local-substitutable.** A local test stand-in exists, such as PGLite for Postgres or an in-memory filesystem. Test with the stand-in running in the suite. The seam is internal, with no port at the module's external interface.
3. **Remote but owned (ports and adapters).** Your own services across a network. Define a port at the seam. The deep module owns the logic and the transport is injected as an adapter: in-memory for tests, HTTP, gRPC, or a queue in production. The logic sits in one deep module even though it's deployed across a network.
4. **True external (mock).** Third-party services you don't control, such as Stripe or Twilio. Inject the dependency as a port, and tests provide a mock adapter.

The sign that you skipped this is an interface with exactly one implementation and no test double, added "for flexibility".
