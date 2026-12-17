from control import main_control
from control import main_control_2
from control import translate_list
from excel import create_excel_file


def main_function(sports):
    if not sports:
        raise ValueError("種目が登録されていません。")

    tournament_results = []
    first_match_map = None
    warnings = []

    for sport in sports:
        sport_name = sport["name"]
        class_main = sport["class_list"]
        class_ex = sport["class_ex_list"]
        apply_first_match_rule = sport.get("apply_first_match_rule", True)

        if not apply_first_match_rule:
            class_list, _, class_num = main_control(class_main, class_ex)
        elif first_match_map is None:
            class_list, now_first_match, class_num = main_control(class_main, class_ex)
            first_match_map = [
                {cls: [sport_name] for cls in slot} for slot in now_first_match
            ]
        else:
            first_match_list = [list(slot.keys()) for slot in first_match_map]
            class_list, now_first_match, class_num, conflicts = main_control_2(
                first_match_list, class_main, class_ex
            )

            while len(first_match_map) < len(now_first_match):
                first_match_map.append({})

            conflict_details = []
            for slot_idx, slot_classes in enumerate(now_first_match):
                for cls in slot_classes:
                    if cls in first_match_map[slot_idx]:
                        other_sports = first_match_map[slot_idx][cls][:]
                        conflict_details.append({
                            "class": translate_list([cls])[0],
                            "other_sports": other_sports,
                            "match_index": slot_idx + 1,
                        })
                    first_match_map[slot_idx].setdefault(cls, []).append(sport_name)

            if conflicts > 0 or conflict_details:
                warnings.append({
                    "name": sport_name,
                    "conflicts": conflicts,
                    "details": conflict_details,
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
