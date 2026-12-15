# Prompt Index — Fresh Build Workflow

Use one prompt per bounded work package, not one prompt per course stage. Every prompt must read `00_GOVERNANCE/WORK_PROGRESS.md`, inspect actual files, update progress and finish with the exact next-turn prompt.

| Order | Prompt | Repeat? | Gate |
|---:|---|---|---|
| 01 | Fresh project architecture and scope | Yes, by decision package | Human approves architecture |
| 02 | Compatibility research and proof | Yes, by technology family | Exact versions approved |
| 03 | Repository bootstrap | Usually once, then corrections | Clean local build |
| 04 | Microservice implementation | Once per service/feature slice | Build/tests pass |
| 05 | Contracts and event integration | Per contract/integration slice | Contract/integration tests |
| 06 | Terraform infrastructure | Per cloud/environment/module | Plan reviewed, deploy approved |
| 07 | AWS CDK track | Per isolated AWS stack | No overlap with Terraform ownership |
| 08 | Environment lifecycle automation | Per provider/resource group | Up/down/up/residual tests |
| 09 | Test, security and observability | Per service/release increment | Evidence captured |
| 10 | Lab and instructor manual | Per lecture/lab | Technical review |
| 11 | Recording script and student materials | Per lecture | Teaching review |
| 12 | Independent release audit | Per Part/release | Human approval |

## Turn protocol
- A turn should complete one bounded work package or a clearly stated subset.
- If unfinished, save a checkpoint and list exact remaining acceptance criteria.
- Next turn: re-read progress and continue the first incomplete criterion. Never restart or assume completion.
- No fixed number of turns is promised. Turn count is determined by file count, complexity, output limits and failures.
