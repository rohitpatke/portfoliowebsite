# Design principles

These principles are the test for every future design change. If a change doesn't serve at least one, reconsider it. Adopted from the 2026-12-04 audit; status **proposed** until approved.

1. **Evidence before ornament.** Every screen leads with something verifiable: a name, a metric, a decision, an artefact. Decoration (collage, motion, metaphors) may support but never precede or gate proof.
   *Test:* remove the decorative element. If nothing is lost but charm, it must not cost load time, attention or accessibility.

2. **Say who, what and how to reach me in the first viewport — at every width.** Name, role, and the two primary actions (Resume, Contact) are visible from 320 px to 1920 px without interaction.

3. **One concept, one label.** Use the glossary in [INFORMATION_ARCHITECTURE.md](INFORMATION_ARCHITECTURE.md#glossary). Conventional labels win over clever ones.

4. **Show the judgement, not just the job.** Case studies keep the Problem → Decisions → Outcomes spine. Decisions show the alternatives and the reason. Outcomes are numbers with units and scope.

5. **Claims match evidence.** Don't label coursework as publications; don't show charts without real data; mark approximations ("~1,600"). Link the artefact or say why it can't be shared.

6. **Accessible by default, not by audit.** WCAG 2.2 AA is the floor. Motion is optional, finite and respects user settings. Every interactive pattern follows the ARIA Authoring Practices.

7. **Calm, flat, legible.** Hairline borders, two radii, no shadows or gradients, two typefaces, one accent per track. Density is fine when hierarchy is clear.

8. **Progressive disclosure.** Home samples; indexes enumerate; detail pages explain. No page tries to do all three.

9. **Tokens, then components, then pages.** New visual values enter through `tokens.css`; new UI is built from existing components or becomes one.

10. **Works without JavaScript; better with it.** Content and navigation never depend on scripts; enhancements (filters, reveal, Quick Peek) announce themselves only when they work.
