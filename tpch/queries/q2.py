import narwhals as nw
from narwhals.typing import FrameT


@nw.narwhalify
def query(
    region_ds: FrameT,
    nation_ds: FrameT,
    supplier_ds: FrameT,
    part_ds: FrameT,
    part_supp_ds: FrameT,
) -> FrameT:
    var_1 = 15
    var_2 = "BRASS"

    final_cols = [
        "s_acctbal",
        "s_name",
        "n_name",
        "p_partkey",
        "p_mfgr",
        "s_address",
        "s_phone",
        "s_comment",
    ]

    return (
        result_q2.group_by("p_partkey")
        .agg(nw.col("ps_supplycost").min().alias("ps_supplycost"))
        .join(
            result_q2,
            left_on=["p_partkey", "ps_supplycost"],
            right_on=["p_partkey", "ps_supplycost"],
        )
        .select(final_cols)
        .sort(
            ["s_acctbal", "n_name", "s_name", "p_partkey"],
            descending=[True, False, False, False],
        )
        .head(100)
    )
