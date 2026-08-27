import os
import platform
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

# OS별 한글 폰트 설정 (Windows: 맑은 고딕, Linux/GitHub Actions: 나눔고딕)
if platform.system() == 'Windows':
    plt.rcParams['font.family'] = 'Malgun Gothic'
else:
    plt.rcParams['font.family'] = 'NanumGothic'
plt.rcParams['axes.unicode_minus'] = False


def generate_attendance_chart(df: pd.DataFrame, output_path: str = "data/attendance_summary_chart.png") -> str:
    """
    정제된 근태 데이터를 기반으로 부서별 이상치 현황 차트를 생성하고 이미지로 저장합니다.
    """
    # 1. 부서별 이상치 집계
    summary = df.groupby('department').agg(
        미태그=('has_missing_tag', 'sum'),
        지각=('is_late', 'sum'),
        연장근로=('is_overtime', 'sum')
    ).reset_index()

    # 2. Long-form 변환
    melted = pd.melt(
        summary, 
        id_vars=['department'], 
        value_vars=['미태그', '지각', '연장근로'],
        var_name='구분', 
        value_name='건수'
    )

    # 3. 차트 스타일 및 그리기
    sns.set_theme(style="whitegrid", font="Malgun Gothic")
    plt.rcParams['font.family'] = 'Malgun Gothic'
    plt.rcParams['axes.unicode_minus'] = False
    
    fig, ax = plt.subplots(figsize=(10, 6))

    palette = {"미태그": "#f59e0b", "지각": "#ef4444", "연장근로": "#3b82f6"}
    barplot = sns.barplot(
        data=melted,
        x='department',
        y='건수',
        hue='구분',
        palette=palette,
        ax=ax
    )

    # 4. 차트 타이틀 및 레이아웃
    ax.set_title("[부서별 일일 근태 이상치 현황] 미태그 · 지각 · 연장근로", fontsize=15, pad=18, fontweight='bold')
    ax.set_xlabel("부서명", fontsize=12, labelpad=10, fontweight='bold')
    ax.set_ylabel("인원 수 (건)", fontsize=12, labelpad=10, fontweight='bold')
    ax.legend(title="유형", title_fontsize='11', loc='upper right')

    # 막대 상단에 건수 숫자 라벨 표시
    for p in barplot.patches:
        height = p.get_height()
        if height > 0:
            ax.annotate(
                f'{int(height)}건',
                (p.get_x() + p.get_width() / 2., height),
                ha='center', va='bottom',
                xytext=(0, 3),
                textcoords='offset points',
                fontsize=10,
                fontweight='bold'
            )

    plt.tight_layout()

    # 5. 이미지 저장
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=300)
    plt.close()

    print(f"📊 부서별 근태 시각화 차트 생성 완료: {output_path}")
    return output_path