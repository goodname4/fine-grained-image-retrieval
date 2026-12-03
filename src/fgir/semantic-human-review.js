/* Pure review transformations; a browser click with explicit human inputs is
 * required. Tests use synthetic fixtures and never create research labels. */
"use strict";
globalThis.SemanticHumanReview = (() => {
  const clone = value => JSON.parse(JSON.stringify(value));
  const norm = value => String(value || "").trim().replace(/\s+/g, " ").toLowerCase();
  const canonical = value => JSON.stringify(value, function(key, item) {
    return item && typeof item === "object" && !Array.isArray(item)
      ? Object.fromEntries(Object.keys(item).sort().map(k => [k, item[k]])) : item;
  });
  const immutable = ["schema_version","sample_id","source_image_id","source_query_id","text","split",
    "group_id","scene_group_id","assigned_to","independent_reviewer","provenance"];
  function assertSource(base, proposed) {
    for (const key of immutable) if (canonical(base[key]) !== canonical(proposed[key]))
      throw Error("禁止修改来源、分配或生成依据：" + key);
  }
  function identity(value) {
    const name = String(value || "").trim();
    if (!name || ["assistant","codex","automatic","agent","bot"].includes(norm(name)))
      throw Error("请填写实际完成审核的真人姓名；不能使用助手身份。");
    return name;
  }
  function apply(record, input) {
    const name = identity(input.name), notes = String(input.notes || "").trim();
    if (!notes) throw Error("请填写自己的看图依据和审核意见。");
    if (!["initial","independent","adjudication"].includes(input.stage)) throw Error("未知审核阶段。");
    if (!["supported","uncertain"].includes(input.sourceLabel)) throw Error("请核验并选择原句视觉判断。");
    const confirmations = new Set(input.confirmed || []);
    const required = ["source","parsing", ...record.variants.map(v => "variant:"+v.id), ...record.units.map(u => "unit:"+u.id)];
    if (required.some(key => !confirmations.has(key))) throw Error("请逐项确认原句、解析、每个变体和组件；不会批量替你勾选。");
    const labels = input.variants || {};
    for (const variant of record.variants) {
      const values = labels[variant.id];
      if (!values || !["supported","contradicted","uncertain","not_applicable"].includes(values.visual)
          || !["acceptable","unacceptable","uncertain"].includes(values.naturalness))
        throw Error("每个保留变体都需要你选择视觉判断和自然性："+variant.id);
    }
    const row = clone(record);
    for (const item of [row,...row.variants,...row.units]) {
      const previous = clone(item.review);
      if (input.stage !== "initial") {
        if (previous.annotator_kind !== "human" || !previous.annotator || !["annotated","reviewed"].includes(previous.status))
          throw Error("独立复核需先有真人初标；请导入初标人导出的文件。");
        if (norm(previous.annotator) === norm(name)) throw Error("初标和独立复核必须由不同真人完成。");
        if (input.stage === "adjudication" && (previous.reviewer_kind !== "human" || !previous.reviewer
            || norm(previous.reviewer) === norm(name))) throw Error("争议裁决需第三位真人，不能使用初标或已有复核人的身份。");
        item.review = {...previous,status:"reviewed",reviewer:name,reviewer_kind:"human",review_notes:notes,
          image_evidence:notes,image_sha256:row.review.image_sha256,disputes:clone(previous.disputes || []),previous_review:previous};
      } else {
        // Construct a fresh initial review so a stale prior reviewer cannot
        // survive a new initial annotation and falsely imply independence.
        item.review = {status:"annotated",annotator:name,annotator_kind:"human",notes,
          image_evidence:notes,image_sha256:row.review.image_sha256,disputes:clone(previous.disputes || []),previous_review:previous};
      }
      item.review.review_date = input.date;
    }
    const disagreement = (item, before, after) => {
      if (input.stage === "independent" && canonical(before) !== canonical(after))
        item.review.disputes.push({kind:"human_label_disagreement",initial:before,independent:after,
          reviewer:name,notes,date:input.date});
      if (input.stage === "adjudication") {
        item.review.disputes = [];
        item.review.adjudicator = name;
        item.review.adjudicator_kind = "human";
        item.review.adjudication_notes = notes;
      }
    };
    disagreement(row,record.source_visual_label,input.sourceLabel);
    row.source_visual_label = input.sourceLabel;
    for (const variant of row.variants) {
      const before = record.variants.find(v => v.id === variant.id);
      disagreement(variant,{visual:before.visual_label,naturalness:before.naturalness},labels[variant.id]);
      variant.visual_label = labels[variant.id].visual;
      variant.naturalness = labels[variant.id].naturalness;
    }
    if (input.stage === "adjudication") for (const unit of row.units) disagreement(unit,null,null);
    row.human_parsing_review = {reviewer:name,reviewer_kind:"human",stage:input.stage,notes,date:input.date};
    return row;
  }
  function exclude(record, variantId, name, reason, date) {
    name = identity(name); reason = String(reason || "").trim();
    if (!reason) throw Error("移除变体需记录自己的看图排除理由。");
    const row = clone(record), variant = row.variants.find(v => v.id === variantId);
    if (!variant) throw Error("未找到待排除变体。");
    const linked = row.units.filter(u => u.variant_id === variantId);
    row.review_exclusions = row.review_exclusions || [];
    row.review_exclusions.push({variant_id:variantId,reason,reviewer:name,reviewer_kind:"human",date,
      original_variant:variant,original_units:linked});
    if (variant.review.annotator_kind === "human" && norm(variant.review.annotator) !== norm(name)) {
      row.review.disputes = row.review.disputes || [];
      row.review.disputes.push({kind:"human_exclusion_disagreement",variant_id:variantId,
        initial_annotator:variant.review.annotator,reviewer:name,reason,date});
    }
    row.variants = row.variants.filter(v => v.id !== variantId);
    row.units = row.units.filter(u => u.variant_id !== variantId);
    return row;
  }
  return {assertSource,apply,exclude};
})();
