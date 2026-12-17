from control   import   main_control
from control   import   main_control_first
from control   import   main_control_first_2
from control   import   translate_list
from excel     import   create_excel_file

def main_function(sports):
    if not sports:
        raise ValueError("登録されていません")

    max_attempts        = 20
    best_results        = None
    min_total_overlap   = float("inf")

    for attempt in range(max_attempts):
        tournament_results  = []
        first_match_list    = None
        total_overlap       = 0
        failed              = False

        for sport in sports:
            sport_name  = sport["name"]
            class_main  = sport["class_list"]
            class_ex    = sport["class_ex_list"]
            use_first_rule  = sport.get("use_first_rule", True)

            if not use_first_rule:
                class_list,class_num = main_control(class_main, class_ex)
            else:
                if first_match_list is None:
                    class_list, first_match_list, class_num = main_control_first(class_main, class_ex)
                else:
                    class_list, first_match_list, class_num, overlap = main_control_first_2(first_match_list, class_main, class_ex)
                    if class_list is None or first_match_list is None:
                        failed  = True
                        break
                    total_overlap   += overlap

            tournament_results.append({
                "name":         sport_name,
                "class_list":   translate_list(class_list),
                "class_num":    class_num
            })

        if failed:
            continue

        if total_overlap == 0:
            best_results = tournament_results
            min_total_overlap = 0
            break

        if total_overlap < min_total_overlap:
            min_total_overlap   = total_overlap
            best_results        = tournament_results

    if best_results is None:
        raise RuntimeError("組み合わせを作成できませんでした。5年生の人数などを確認してください。")
    if min_total_overlap > 0:
            print(f"※完全に重複をなくすことができなかったため、重複が最小（計{min_total_overlap}件）の組み合わせを採用しました。")

    create_excel_file(tournament_results)  

    return tournament_results
