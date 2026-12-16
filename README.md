# EchoLab

**How much can one Like change your next recommendation?** EchoLab is a local Python teaching tool for students exploring feedback loops in recommendation systems. Compare four lists, change the probability of the next card, then replay three ranking policies under the same random seeds.

中文界面，Python 3.10+，无需安装第三方库。公开示例为 40 条虚构数据，不含真实账号记录。启动后可通过“导入 CSV”选择 [samples/demo.csv](samples/demo.csv)。

## Personal starting profile

Import `samples/demo.csv` in 小红书观察 and click 用我的画像运行对照实验. The ten-topic simulation averages the topic proportions of nonempty Saved, Liked and History groups, excluding Discover. Each weight is 1 + 10 times the mean share. An automatic equal-weight control uses two votes per topic. Favorite and exploration remain adjustable. The separate six-topic exercise is unchanged. Exported results can contain inferred preferences. Keep your own data private.

Run `python3 -B profile_check.py` for the ten-topic comparison. See `docs/evidence/testing/profile.txt`.

In the 40-row demo, 30 actions contribute to the profile. Study starts at 26.7% under interest weighting. With Study as the preference, 300 rounds, seeds 42–61 and 30% exploration, the mixed score is **30.44** with the demo profile and **24.47** with ten equal weights.

[bridge.py](bridge.py) displays the starting weights and the matched comparison. [profile_check.py](profile_check.py) reproduces the ten-topic results locally.

## Run locally

From the repository root, run the command below. Python 3.10+ and a browser with JavaScript are sufficient. No account, API key or package installation is needed. The app runs on the loopback interface. Use one tab at a time.

```sh
python3 -B main.py
```

On Windows, run `py -3 -B main.py`. On a Mac, the supplied .command launcher is optional. If the browser does not open, paste the address printed by the terminal into the browser. The port is assigned automatically. Optional flags include `--no-browser` and `--port 8080`. Press Control+C to stop the service.

## 五步复现 / Five-step walkthrough

Paths below are relative to this README. The initial page is 小红书观察. The interface is in Chinese. The walkthrough pairs each control with its meaning.

1. **导入 CSV / Import.** 在“小红书观察”点击“导入 CSV”，选择 `samples/demo.csv`。Expect 40 records in four groups. Each source has 10 records.
2. **观察 / Compare.** 点上排“点赞”再点“浏览记录”，下方十个主题按钮用于增加记录。Entertainment accounts for 6/10 likes (60.0%). The Study bars show 2/10 (20.0%) in Discover and 7/10 (70.0%) in History. The gap is 50.0 percentage points. Use 保存 CSV to export all sources and 打印对比图 for a printed view.
3. **推荐体验 / Try feedback.** 从全新会话开始，探索为 0%，选“不一定”，给第一张设计卡点一次“喜欢”。Design goes from 16.7% to 44.4% and the next card is Science. 已看分布 shows Design at 100% of one rated card. 下条概率 shows its future odds. Preview 30% exploration to see 36.1%. Only 应用到信息流 changes the rule.
4. **对照实验 / Compare policies.** 选“等权起点”、科学、300 轮、种子 42、重复 20 次。点 30% 后按“运行对照实验”。The mean scores should be 0.52, 75.15 and 32.45. Export 60 CSV records or an SVG. At 0%, Mixed matches Interest. At 100%, Mixed matches Random. Run after each change and return to 30% for the report.
5. **学习报告 / Review.** 三道题依次选第 2、1、3 项，点“查看答案与解析”，应显示 3/3。Click 保存当前报告 to save the simulation and quiz as offline HTML. Personal observations require a separate CSV export from 小红书观察.

## Six-topic baseline at 30% exploration

The same simulated reader prefers Science. Three policies see matched random draws over 300 rounds for each of 20 seeds (42–61). The score measures topic concentration from 0 to 100. Higher values indicate a narrower mix.

| Policy | Mean concentration | Simulated Like rate |
| --- | ---: | ---: |
| Uniform random | 0.52 | 23.88% |
| Interest weighted | 75.15 | 76.92% |
| 30% uniform exploration | 32.45 | 58.45% |

![Concentration over time and summary by policy](docs/chart.svg)

With these assumptions, mixing in uniform draws lowered mean concentration by 42.70 points and the simulated Like rate by 18.47 percentage points compared with interest weighting. The chart traces the first seed. The table averages all seeds. These values describe a teaching model. The six-topic example ignores imports. The optional ten-topic experiment initializes weights from action shares without training a model.

## Code map

[Workflow](docs/evidence/architecture/01-workflow-EN.svg) · [Architecture](docs/evidence/architecture/02-architecture-EN.svg) · [Experiment calls](docs/evidence/architecture/03-calls-EN.svg)

- [main.py](main.py) starts the local server and routes requests to a single session.
- [rednote.py](rednote.py) checks each CSV row before replacement and compares sources using separate denominators. [rednote_view.py](rednote_view.py) renders the notebook.
- [model.py](model.py) samples from weighted probabilities and computes concentration from normalized Shannon entropy. At exploration fraction *e*, each topic receives (1 − *e*) × its weight share + *e* / number of topics.
- [views.py](views.py), [posters.py](posters.py) and [web/](web/) present the interactive feed, quiz and charts. [storage.py](storage.py) and [exports.py](exports.py) handle local persistence and exports.

## 验证 / Verify

 T01–T12 分别覆盖小红书观察、推荐体验、对照实验和学习报告。每个功能均包含正常、边界和错误输入。运行第一条命令可逐项对照[原始实测记录](docs/evidence/testing/T01-T12.md)，不会改动本地学习记录。

The first command replays the twelve cases using temporary state. Compare its output with [the recorded run](docs/evidence/testing/T01-T12.md). These twelve cases overlap the 44-test suite and are reported separately. The latest full suite log is [unittest-verified.txt](docs/evidence/testing/unittest-verified.txt).

```sh
python3 -B verify_cases.py
python3 -B -m unittest discover -s tests -v
python3 -B reproduce.py
python3 -B benchmark.py
```

The suite contains 44 checks, including local HTTP tests that require permission to bind a loopback port. `reproduce.py` creates `results/profile.svg`, `results/chart.svg`, `results/results.csv` and `results/sweep.csv`. It reproduces only simulation results. The benchmark compares two counting methods over seven batches of 500 calls. Durations vary with hardware and load.

## 输入校验 / Check input handling

To test a failed replacement after loading the sample, select `docs/evidence/testing/invalid-topic.csv` and confirm the replacement request. The topic on line 3 must be rejected. The previous 40 rows remain available for export. The invalid file is a test fixture only.

观察样本使用 UTF-8。首行为“来源,类别”，用英文逗号分隔，每行一个主类别。四种来源和十种主题见页面，最多 3,000 条，文件不超过 128 KB。空模板 `samples/小红书记录模板.csv` 只用于自行填写。保存覆盖前请先导出需要保留的记录。撤销只作用于当前选择的来源。

## 结果口径 / Interpretation

Real-world lists can overlap and may cover different periods. A difference in shares is not a click-through rate. The simulator has 24 fictional titles across six topics. Like adds 3 to the weight, Skip adds 0 and 少看 subtracts 2, with a minimum of 1. The simulated reader likes the preferred topic with probability 85% and other topics with probability 12%. These are assumptions.

Each exported experiment row describes one policy and seed. Indices start at zero. For six topics, read `favorite`, `first_topics` and `counts` in the order in `samples/topics.json`. For ten topics, use the exported `topics` column. The profile export includes `equal_scores` in Random, Interest, Explore order. The first 30 draws support replay. `rolling_50` stores recent-window scores sampled every 10 rounds and at the end. The displayed curve uses the first seed. The summary averages complete runs, and SD is the sample standard deviation across seeds.

## 保存与限制 / Storage and limitations

- Observation rows are held in memory. Save them before stopping Python. The app cannot retrieve a RedNote account or recordings.
- Simulated ratings are saved under `data/session.json`. A restart restores ratings, while the quiz, initial prediction, current exploration setting and last experiment do not persist. Save reports before a reset. The simulation reset leaves observation rows intact.
- If a saved session is corrupt or topic order changed, stop the server, back up and move the session file, and restore the original topic catalogue. Refresh an outdated tab after the program rejects a stale action.
- The sample contains ten invented observations per source. Keep personal CSVs outside the repository. Do not publish personal data or distribute raw recordings. The app is designed for one local user. Neither a high concentration score nor a quiz score establishes a person's beliefs or a long-term learning effect.

## Development

This project began as an individual Python course project. The student selected the topic, prepared the original presentation, supplied observations for the private classroom version, requested design improvements and tested the application. OpenAI Codex assisted with design, generated application and test code, and helped with documentation and verification. This public edition uses a separate synthetic fixture.
