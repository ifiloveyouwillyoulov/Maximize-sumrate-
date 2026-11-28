"""Cost table, exact objective-call counts: 366,000 / 6,020 / 7,440,400 / 486,400 / 15.3x

Both levels evaluate their initial population once, so the counts are
meta_pop * (meta_iters + 1) * pop * (base_iters + 1) and pop * (generations + 1)
(verified by wrapping the objective with a counter). The older table
(345,600 / 6,000 / 15.1x) omitted those two initial evaluations.

Mirror of matlab/alg/evaluation_budget.m"""

from .Alg_MetaDE_Core import PROFILES


def evaluation_budget(profile="BALANCED_1TO2H_2026Q1", generations=300,
                      pop_size=20, n_runs=20):
    """Cost table of PAPER_DRAFT_EN.md IV-C, with exact call counts."""
    meta_iters, meta_pop, base_iters = PROFILES[profile]
    stage1 = meta_pop * (meta_iters + 1) * pop_size * (base_iters + 1)
    stage2 = pop_size * (generations + 1)
    return {
        "stage1": stage1,
        "stage2": stage2,
        "no_transfer": n_runs * (stage1 + stage2),
        "with_transfer": stage1 + n_runs * stage2,
        "ratio": n_runs * (stage1 + stage2) / (stage1 + n_runs * stage2),
    }
