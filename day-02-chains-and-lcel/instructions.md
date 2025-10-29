# Day 2: Chains & LCEL - Instructions

## Overview
Build a marketing content pipeline that generates product descriptions, translates them to multiple languages, and performs parallel analyses.

**Time Estimate:** 30 minutes

## Prerequisites
- Completed Day 1
- LLM provider configured
- Understand basic prompts and templates

## Step-by-Step Guide

### **Task 1: Create Product Description Generator** (5 min)

**Goal:** Build a chain that generates compelling product descriptions.

**What to do:**
```python
description_prompt = ChatPromptTemplate.from_template("""...""")
description_chain = description_prompt | llm | StrOutputParser()
```

**Key concepts:**
- Use `|` to chain components
- `StrOutputParser()` converts LLM response to string
- Template variables: `{product_name}`, `{features}`, `{target_audience}`

**Common mistakes:**
- Forgetting `StrOutputParser()` at the end
- Not including all required variables in template

---

### **Task 2: Add Translation Chain** (5 min)

**Goal:** Create a reusable translation chain.

**Pattern:**
```python
translation_prompt = ChatPromptTemplate.from_template(
 "Translate to {language}: {text}"
)
translation_chain = translation_prompt | llm | StrOutputParser()
```

**Test it:**
```python
result = translation_chain.invoke({
 "text": "Hello world",
 "language": "Spanish"
})
```

---

### **Task 3: Combine Chains Sequentially** (7 min)

**Goal:** Chain description → translation.

**The pattern:**
```python
combined = (
 description_chain
 | (lambda desc: {"text": desc, "language": "French"})
 | translation_chain
)
```

**Why the lambda?**
- `description_chain` outputs a string
- `translation_chain` expects `{"text": ..., "language": ...}`
- Lambda transforms the data between steps

**Debugging tip:**
Add print statements:
```python
combined = (
 description_chain
 | (lambda x: (print(f"Generated: {x}"), x)[1])
 | (lambda desc: {"text": desc, "language": "French"})
 | translation_chain
)
```

---

### **Task 4: Parallel Analysis** (8 min)

**Goal:** Run 3 analyses simultaneously.

**Use RunnableParallel:**
```python
from langchain_core.runnables import RunnableParallel

analysis_chain = RunnableParallel(
 sentiment=sentiment_prompt | llm | StrOutputParser(),
 seo_keywords=seo_prompt | llm | StrOutputParser(),
 age_group=age_prompt | llm | StrOutputParser()
)
```

**Create 3 prompts:**
1. **Sentiment:** "Analyze sentiment... Reply with: Positive/Negative/Neutral"
2. **SEO:** "Extract 5 keywords... Reply with comma-separated list"
3. **Age:** "Target age group... Reply with age range"

**Result structure:**
```python
{
 "sentiment": "Positive",
 "seo_keywords": "smart, home, voice, control, automation",
 "age_group": "25-45"
}
```

---

### **Task 5: Complete Pipeline** (5 min)

**Goal:** Combine everything - generate, analyze, translate.

**Structure:**
```python
marketing_pipeline = (
 description_chain # Generate description
 | RunnableParallel(
 original=RunnablePassthrough(), # Keep original
 analysis=analysis_chain, # Analyze
 spanish=translation_chain, # Translate to Spanish
 french=translation_chain # Translate to French
 )
)
```

**Remember:** You need to transform data for translations:
```python
spanish=(lambda x: {"text": x, "language": "Spanish"}) | translation_chain
```

**Expected output:**
```python
{
 "original": "Generated description...",
 "analysis": {...},
 "spanish": "Descripción en español...",
 "french": "Description en français..."
}
```

---

## Common Errors & Solutions

### Error: "Expected dict, got str"
**Cause:** Data format mismatch between chain steps.

**Solution:** Add transformation:
```python
| (lambda x: {"expected_key": x})
```

### Error: "Missing key in template"
**Cause:** Template expects `{variable}` but you didn't provide it.

**Solution:** Check `invoke()` includes all variables:
```python
chain.invoke({"var1": "value1", "var2": "value2"})
```

### Parallel chain not working
**Cause:** Each branch needs proper input format.

**Solution:** Wrap in lambda if needed:
```python
RunnableParallel(
 branch1=(lambda x: {"text": x}) | chain1,
 branch2=(lambda x: {"text": x}) | chain2
)
```

---

## Testing Your Work

Run the validation cell - all 5 tests should pass:
- Test 1: Description chain created
- Test 2: Translation chain created
- Test 3: Combined chain working
- Test 4: Parallel analysis working
- Test 5: Complete pipeline functional

---

## Time-Saving Tips

1. **Test each chain independently** before combining
2. **Print intermediate outputs** to debug data flow
3. **Use simple prompts first**, then refine
4. **Check data types** - string vs dict is common issue

---

## Expected Results

**Task 1:** Product description in English
**Task 2:** Text translated to target language
**Task 3:** Description generated AND translated
**Task 4:** 3 analyses completed in parallel
**Task 5:** Complete pipeline with all features

---

## Extension Challenges

After completing the main project:

1. **Streaming:** Implement streaming for real-time content
 ```python
 for chunk in chain.stream(input):
 print(chunk, end="")
 ```

2. **Batch Processing:** Use `.batch()` for multiple products
 ```python
 results = chain.batch([product1, product2, product3])
 ```

3. **Error Handling:** Add try/except and fallbacks

4. **A/B Testing:** Generate 2 versions and compare

5. **More Languages:** Add German, Italian, Japanese

---

## Troubleshooting

### "Rate limit" errors
- Add small delays: `import time; time.sleep(1)`
- Or use a provider with higher limits (Groq, Gemini)

### Slow performance
- Use parallel execution where possible
- Consider using faster/smaller models
- Batch similar operations

### Inconsistent outputs
- Lower temperature (0.1-0.3) for more consistency
- Add explicit format instructions
- Use few-shot examples in prompts

---

## Going Further

**Real-world applications:**
- Automated content localization
- SEO optimization pipelines
- Social media management
- Email campaign generation
- Product catalog management

**Next lesson preview:**
Day 3 adds **memory** to chains, enabling conversational context!

---

**Questions?** Compare with `project_solution.ipynb` for complete implementation.
