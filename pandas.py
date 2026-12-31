def matches_per_season(matches):
    result = matches.groupby("year").size()
    return result

def toss_impact(matches):
    m = matches[matches["winner"].notna()]
    result = m["toss_winner"] == m["winner"]
    return result.mean()

def decision_results(matches):
    m = matches[matches["winner"].notna()]
    m = m.copy()
    m["toss_won"] = m["toss_winner"] == m["winner"]

    result = m.groupby("toss_decision")["toss_won"].mean()
    return result

def top_scorers(matches, deliveries):
    d = deliveries.merge(matches[["match_id", "year"]], on="match_id")

    result = d.groupby(["year", "batter"])["batsman_runs"].sum()
    result = result.reset_index()

    result = result.sort_values(["year", "batsman_runs"],
                                ascending=[True, False])

    result = result.drop_duplicates("year")

    result = result.rename(columns={"batsman_runs": "runs"})

    return result[["year", "batter", "runs"]]

def venue_scores(matches, deliveries, min_matches=20):
    d = deliveries[deliveries["inning"] == 1]

    total = d.groupby("match_id")["total_runs"].sum()

    result = total.reset_index()

    result = result.merge(matches[["match_id", "venue"]], on="match_id")

    final = result.groupby("venue")["total_runs"].agg(
        matches="count",
        avg_score="mean"
    )

    final = final[final["matches"] >= min_matches]

    return final.sort_values("avg_score", ascending=False)

def team_win_rates(matches):
    m = matches[matches["winner"].notna()]

    teams = pd.concat([
        m[["team1", "winner"]].rename(columns={"team1": "team"}),
        m[["team2", "winner"]].rename(columns={"team2": "team"})
    ])

    result = teams.groupby("team").agg(
        played=("team", "count"),
        won=("winner", lambda x: (x == x.name).sum())
    )

    result["win_rate"] = result["won"] / result["played"]

    return result.sort_values("win_rate", ascending=False)

def strike_rates(deliveries, min_balls=500):
    d = deliveries[deliveries["extras_type"] != "wides"].copy()

    result = d.groupby("batter").agg(
        runs=("batsman_runs", "sum"),
        balls=("batter", "count")
    )

    result = result[result["balls"] >= min_balls]

    result["strike_rate"] = result["runs"] * 100 / result["balls"]

    return result.sort_values("strike_rate", ascending=False)

def phase_table(matches, deliveries):
    d = deliveries.merge(matches[["match_id", "year"]], on="match_id")

    def get_phase(over):
        if over <= 5:
            return "powerplay"
        elif over <= 14:
            return "middle"
        else:
            return "death"

    d = d.copy()
    d["phase"] = d["over"].apply(get_phase)

    result = d.pivot_table(
        index="year",
        columns="phase",
        values="total_runs",
        aggfunc="mean"
    )

    return result[["powerplay", "middle", "death"]]

