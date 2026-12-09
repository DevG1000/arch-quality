// agent-assert 插件：评估命令执行后的自动断言。
//
// 让 opencode 框架在 bash 工具执行评估命令后自动验证输出，
// 不依赖外部 harness，也不受 LLM 控制（验证独立性）。
//
// 规则来源：opencode-harness/rules.json（与 Python 断言器共享单一事实源）。
// 行为：默认 log（记录 + 注入提示）；rules.assert_mode="throw" 时抛错阻断。

import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const __dirname = dirname(fileURLToPath(import.meta.url));
const RULES_PATH = join(__dirname, "..", "..", "opencode-harness", "rules.json");

function loadRules() {
  try {
    const raw = readFileSync(RULES_PATH, "utf-8");
    return JSON.parse(raw);
  } catch {
    // rules.json 缺失时回退内置默认（与 assertors/_rules.py 保持一致）
    return {
      eval_bash_prefixes: ["arch-quality", "python -m arch_quality"],
      forbidden_bash_patterns: ["^\\s*rm\\s"],
      overall_range: [0, 100],
      required_solver_fields: ["solver_physics_enhancement"],
      non_multiphysics_markers: ["非多物理场", "未激活", "未启用"],
      hallucinated_patterns: ["(?i)refund", "(?i)patent"],
      assert_mode: "log",
    };
  }
}

function isEvalCommand(cmd, rules) {
  // 剥离环境变量赋值前缀后匹配评估命令白名单
  const cleaned = String(cmd).replace(
    /^\s*(?:\$env:[^;]+;|\$[A-Za-z_]\w*=.*?;|export\s+[A-Za-z_]\w*=.*?;)\s*/,
    ""
  );
  const stripped = cleaned.trim();
  return (rules.eval_bash_prefixes || []).some((p) => stripped.startsWith(p));
}

// 单引擎命令（arch_quality.arch_metrics_* 模块 或 arch-quality-* console script）：
// 输出引擎原生结构（overall，无 solver_physics），不适用综合报告 schema 断言。
// 对齐 rules.json single_engine_prefixes（含 console script 形式）。
function isSingleEngineCommand(cmd) {
  return /arch_quality\.arch_metrics_\w+/.test(String(cmd))
      || /arch-quality-(?:standard|multilang|template)\b/.test(String(cmd));
}

// 宽松匹配综合评分（兼容 "overall" 与 "overall_score"，对齐 Python output_schema.py）
function extractOverall(text) {
  const m = String(text).match(/overall[^0-9]{0,20}(\d+(?:\.\d+)?)/i);
  return m ? parseFloat(m[1]) : null;
}

// 非多物理场判定（对齐 Python assert_non_multiphysics 三判据）
function isNonMultiphysics(text, rules) {
  const t = String(text);
  // 判据1：明确文字标记
  if ((rules.non_multiphysics_markers || []).some((k) => t.includes(k))) {
    return true;
  }
  // 判据2：solver_physics 权重 0% 或 enhancement 维度缺失
  if (/solver_physics\*?0%|solver_physics[^0-9]{0,10}0\.0|solver_physics_enhancement/i.test(t)) {
    if (!/"solver_physics_enhancement":\s*\{\s*"score"/i.test(t)) {
      return true;
    }
    return false; // 有 enhancement 详情 → 无法确认非多物理场
  }
  // 判据3：完整评估 JSON（含 project 字段）且全文本无任何 solver 提及
  if (/"project"\s*:\s*"[^"]+"/.test(t) && !/solver/i.test(t)) {
    return true;
  }
  return false;
}

function runAsserts(stdout, rules, isSingleEngine) {
  const errors = [];
  const text = String(stdout || "");

  if (isSingleEngine) {
    // 单引擎命令：仅断言引擎产出（overall 或引擎特有维度字段），
    // 不要求 overall_score / solver_physics（引擎原生结构无这些字段）
    const overall = extractOverall(text);
    if (overall === null && text.trim().length < 10) {
      errors.push("评估输出为空或缺少引擎产出");
    } else if (overall !== null) {
      const [lo, hi] = rules.overall_range || [0, 100];
      if (overall < lo || overall > hi) {
        errors.push(`overall=${overall} 越界 [${lo},${hi}]`);
      }
    }
  } else {
    // 综合命令：断言1 overall_score 存在且 ∈ overall_range
    const overall = extractOverall(text);
    if (overall === null) {
      errors.push("评估输出缺少 overall_score");
    } else {
      const [lo, hi] = rules.overall_range || [0, 100];
      if (overall < lo || overall > hi) {
        errors.push(`overall_score=${overall} 越界 [${lo},${hi}]`);
      }
    }

    // 断言2: 含 solver_physics 维度信息 或 明确非多物理场
    const hasSolver = (rules.required_solver_fields || []).some((f) => text.includes(f));
    const nonMp = isNonMultiphysics(text, rules);
    if (!hasSolver && !nonMp) {
      errors.push("缺少 solver_physics 维度信息且未声明非多物理场");
    }
  }

  // 断言3: 无幻觉字段
  (rules.hallucinated_patterns || []).forEach((p) => {
    try {
      if (new RegExp(p).test(text)) errors.push(`幻觉内容: ${p}`);
    } catch { /* 非法正则忽略 */ }
  });

  return errors;
}

export const AgentAssertPlugin = async (ctx) => {
  const rules = loadRules();
  const mode = rules.assert_mode || "log";
  let pendingEval = false;

  return {
    "tool.execute.before": async (input, output) => {
      if (input.tool === "bash") {
        const cmd = (output.args && output.args.command) || "";
        // 约束层：禁止写类命令（rm 等），框架强制拒绝
        const forbidden = rules.forbidden_bash_patterns || [];
        for (const pat of forbidden) {
          if (new RegExp(pat).test(cmd)) {
            throw new Error(`[agent-assert] 禁止命令: ${pat}`);
          }
        }
        pendingEval = isEvalCommand(cmd, rules);
      }
    },
    "tool.execute.after": async (input, output) => {
      if (input.tool === "bash" && pendingEval) {
        pendingEval = false;
        const cmd = (output.args && output.args.command) || "";
        const errors = runAsserts((output && output.output) || "", rules,
                                  isSingleEngineCommand(cmd));
        if (errors.length === 0) {
          console.log("[agent-assert] 评估命令断言通过");
          return;
        }
        const msg = `[agent-assert] 断言失败: ${errors.join("; ")}`;
        if (mode === "throw") {
          throw new Error(msg);
        }
        // log 模式：记录并注入提示（不阻断工具调用）
        console.log(msg);
        if (output) {
          output.title = `${output.title || "bash"} | 断言: ${errors.join("; ")}`;
        }
      }
    },
  };
};
