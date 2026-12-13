from control import main_control
from control import main_control_2
from control import translate_list
from excel import create_excel_file


def main_function(sports):
    if not sports:
        raise ValueError("種目が登録されていません。")

    tournament_results = []
    first_match_list = None
    warnings = []

    for sport in sports:
        sport_name = sport["name"]
        class_main = sport["class_list"]
        class_ex = sport["class_ex_list"]
        apply_first_match_rule = sport.get("apply_first_match_rule", True)

        if not apply_first_match_rule:
            class_list, _, class_num = main_control(class_main, class_ex)
        elif first_match_list is None:
            class_list, first_match_list, class_num = main_control(class_main, class_ex)
        else:
            class_list, first_match_list, class_num, conflicts = main_control_2(
                first_match_list, class_main, class_ex
            )
            if conflicts > 0:
                warnings.append({
                    "name": sport_name,
                    "conflicts": conflicts,
                })

        tournament_results.append({
            "name": sport_name,
            "class_list": translate_list(class_list),
            "class_num": class_num,
        })

    save_path = create_excel_file(tournament_results)

    return {
        "results": tournament_results,
        "excel_path": str(save_path.resolve()),
        "warnings": warnings,
    }
