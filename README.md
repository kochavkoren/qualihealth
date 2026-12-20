# QUALI Health

Before we ask patients to trust AI, ask what the institution lets them know, question, or challenge. Call a system an “assistant,” and you have already directed attention somewhere: toward the help it offers, perhaps away from the judgment it displaces. QUALI Health starts with a more modest question: what does the public record let us say about that use, and what does it leave us unable to say?

## How We Read the Public Record

An open repository should teach people how to use it. Every catalog claim should lead to a public source, an exact passage, and a reason for the way we classified it. The reader should be able to retrace the route and disagree with us.

We draw this principle from Fürst, Breuer, and colleagues’ [*A Format of Its Own*](https://doi.org/10.17645/mac.13581). Their editorial informs how we document and teach the resource. The categories and exercises are our application to health AI policy.

## Start Here

- Sources (`data/sources.csv`): Find the issuing authority, official document, version, and date checked.
- Provisions (`data/provisions.csv`): Find the passage, its scope, and the obligation or exception it describes. Match its source ID to the sources table.
- Codebook (`CODEBOOK.md`): See what the fields mean and how we classify.
- Coverage (`COVERAGE.md`): Check what was searched before interpreting a gap.
- Contributing (`CONTRIBUTING.md`) and Changelog (`CHANGELOG.md`): Learn how to challenge an entry and see what changed.

The catalog files are not published yet. The exercises below use fictional entries to teach the method.

### Practice 1: Follow a rule back to its source

Imagine that entry P-001 describes an AI-generated patient message and points to source S-001, section 4. Open S-001 and find the cited passage. Ask: What is the act? Who is responsible? Under what conditions does the requirement apply? Check the document's status and any exception before you summarize it. What would go missing if you called it simply “the AI rule”?

### Practice 2: Compare two jurisdictions without mistaking silence for absence

Ask the same question in both places: Does the source describe how a patient can reach a person after receiving an AI-generated message? In the first example, the passage directs patients to a named contact. In the second, the document is about this use but says nothing about a contact. Record “not mentioned in this source,” not “no right to contact a person.” If you have not checked a relevant source, record “not yet verified.”

Keep each jurisdiction’s data-protection baseline distinct from its rules for a specific healthcare use. The federal US layer is separate from the 50 states and Washington, D.C. No patient records belong in this catalog.
