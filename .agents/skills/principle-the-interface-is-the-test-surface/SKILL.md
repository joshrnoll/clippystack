---
name: principle-the-interface-is-the-test-surface
description: "Apply when writing or keeping tests, or when shaping a module so it can be tested."
disable-model-invocation: true
metadata:
  principle-group: "Design"
  principle-when: "Writing tests or shaping a module for testability."
  principle-rule: "Test through the interface callers use, and replace shallow tests instead of layering on top."
---

# The Interface Is the Test Surface

Callers and tests cross the same seam. If you want to test past the interface, the module is probably the wrong shape.

Good interfaces make testing natural:

1. **Accept dependencies, don't create them.**

   ```typescript
   // Testable
   function processOrder(order, paymentGateway) {}

   // Hard to test
   function processOrder(order) {
     const gateway = new StripeGateway();
   }
   ```

2. **Return results, don't produce side effects.**

   ```typescript
   // Testable
   function calculateDiscount(cart): Discount {}

   // Hard to test
   function applyDiscount(cart): void {
     cart.total -= discount;
   }
   ```

3. **Small surface area.** Fewer methods means fewer tests. Fewer params means simpler setup.

**Replace, don't layer.** When you deepen modules, write new tests at the deepened module's interface and delete the old unit tests on the shallow modules. They became waste. Tests assert on observable outcomes through the interface, not internal state, so they survive internal refactors. If a test has to change when the implementation changes, it is testing past the interface.

The sign that you skipped this is a pure function extracted just for testability while the real bugs hide in how it's called.
