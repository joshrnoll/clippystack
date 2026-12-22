# Model threats with STRIDE

Review every proposed new component and every major change to an existing component's architecture. Changes to trust boundaries, privileges, sensitive data flows, or dependencies critical to availability can qualify even when the public interface stays the same.

1. Sketch the proposed design. Identify the affected assets, actors, entry points, dependencies, data stores, and data flows. Mark trust boundaries, where the system's trust assumptions change. For an existing component, compare the current and proposed designs to see which risks change.
2. Check the affected components and flows against all six STRIDE categories. Pay particular attention to flows that cross trust boundaries.

   - **Spoofing.** Can an actor impersonate a user, service, or device?
   - **Tampering.** Can an actor change data, code, or configuration without permission?
   - **Repudiation.** Can an actor deny an action because the system cannot attribute it reliably?
   - **Information disclosure.** Can data reach someone who lacks permission to see it?
   - **Denial of service.** Can legitimate users lose access to the system or a dependency?
   - **Elevation of privilege.** Can an actor gain permissions beyond those granted?

3. Record each credible threat with its category, affected component or flow, likelihood, and impact. Note the existing or proposed mitigation, how to verify it, and what risk remains. Briefly explain any category that does not apply and flag assumptions that still need evidence.
4. Include the findings in the design decision. Use them to compare options and state which mitigations the design needs and which risks need follow-up or explicit acceptance.

For more on the method, see [ThreatModeler's STRIDE methodology guide](https://www.threatmodeler.ai/resources/blog/stride-threat-modeling-methodology).
