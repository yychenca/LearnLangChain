# Day 1: Prompts & Basic LLM Calls - Instructions

## Overview
Build a fitness assistant that generates personalized workout plans using LangChain's prompt templates and output parsers.

**Time Estimate:** 30 minutes

## Prerequisites
- Conda environment activated: `conda activate langchain-course`
- OpenAI API key in `.env` file
- Completed `lesson.ipynb` or read `lesson.html`

## Setup Instructions

### 1. Start Jupyter Notebook
```bash
cd day-01-prompts-and-basic-llm-calls
jupyter notebook
```

### 2. Open `project.ipynb`

### 3. Run the setup cell to verify your environment

## Step-by-Step Guide

### **Task 1: Define Exercise Model** (5 minutes)

**What to do:**
Create a Pydantic model for a single exercise.

**Hints:**
```python
from pydantic import BaseModel, Field

class Exercise(BaseModel):
 name: str = Field(description="Name of the exercise")
 # Add more fields: sets, reps, rest_seconds
```

**Expected fields:**
- `name` (str): Exercise name
- `sets` (int): Number of sets
- `reps` (int): Repetitions per set
- `rest_seconds` (int): Rest time between sets

**Common mistakes:**
- Forgetting to import `Field` from pydantic
- Not using Field() with descriptions
- Wrong data types (use int for numbers, not str)

---

### **Task 2: Define WorkoutPlan Model** (5 minutes)

**What to do:**
Create a model for a complete workout plan that contains multiple exercises.

**Hints:**
```python
from typing import List

class WorkoutPlan(BaseModel):
 title: str = Field(description="Title of the workout plan")
 exercises: List[Exercise] = Field(description="List of exercises")
 # Add: duration_minutes, difficulty, warmup, cooldown
```

**Expected fields:**
- `title` (str)
- `duration_minutes` (int)
- `difficulty` (str)
- `warmup` (str)
- `exercises` (List[Exercise]) - This is a list of Exercise objects!
- `cooldown` (str)

**Common mistakes:**
- Forgetting `List[Exercise]` for nested models
- Not importing `List` from typing
- Misspelling field names

**Debugging tip:**
Run the test cell - it will create sample objects to verify your structure.

---

### **Task 3: Create Output Parser** (3 minutes)

**What to do:**
Create a `PydanticOutputParser` that will convert LLM text into WorkoutPlan objects.

**Hints:**
```python
from langchain.output_parsers import PydanticOutputParser

workout_parser = PydanticOutputParser(pydantic_object=WorkoutPlan)
```

**Expected behavior:**
- `workout_parser.get_format_instructions()` should return JSON schema instructions
- These instructions tell the LLM how to format its response

**Test it:**
```python
print(workout_parser.get_format_instructions())
```
You should see JSON formatting instructions.

---

### **Task 4: Create Prompt Template** (7 minutes)

**What to do:**
Create a `ChatPromptTemplate` that generates workout plans.

**Structure needed:**
1. **System message:** Define the AI's role as a fitness trainer
2. **User message:** Include variables for customization

**Hints:**
```python
from langchain.prompts import ChatPromptTemplate

workout_template = ChatPromptTemplate.from_messages([
 ("system", "You are an expert fitness trainer. {format_instructions}"),
 ("user", "Create a {fitness_level} workout...")
])
```

**Required variables:**
- `{fitness_level}` - beginner/intermediate/advanced
- `{duration}` - workout length in minutes
- `{focus_area}` - what to focus on (cardio, strength, etc.)
- `{equipment}` - available equipment
- `{format_instructions}` - from the parser

**Tips:**
- Be specific in your instructions to the AI
- Tell it to include warmup and cooldown
- Suggest 4-6 exercises for variety

**Common mistakes:**
- Forgetting `{format_instructions}` in the system message
- Not including all required variables in the user message
- Using wrong quote style (use triple quotes for multiline strings)

---

### **Task 5: Generate Workout Plans** (10 minutes)

**What to do:**
Implement the `generate_workout_plan()` function that ties everything together.

**The flow:**
```python
def generate_workout_plan(fitness_level, duration, focus_area, equipment):
 # 1. Format the template with variables
 prompt = workout_template.format_messages(
 fitness_level=fitness_level,
 duration=duration,
 focus_area=focus_area,
 equipment=equipment,
 format_instructions=workout_parser.get_format_instructions()
 )

 # 2. Send to LLM
 response = llm.invoke(prompt)

 # 3. Parse the response
 workout_plan = workout_parser.parse(response.content)

 return workout_plan
```

**Expected output:**
A `WorkoutPlan` object with:
- Structured data (not just text!)
- All fields filled in
- Exercises as a list of Exercise objects

**Common mistakes:**
- Forgetting to include `format_instructions` when formatting the template
- Not using `.content` to get the text from the response
- Not returning the parsed object

**Debugging:**
If you get a parsing error:
1. Print `response.content` to see raw LLM output
2. Check if format instructions were included
3. Verify your Pydantic models have correct field names

---

## Validation

Run the validation cell at the end of the notebook. All 5 tests should pass:
- Test 1: Exercise model structure
- Test 2: WorkoutPlan model structure
- Test 3: Parser configuration
- Test 4: Template creation
- Test 5: End-to-end generation

## Expected Behavior

When complete, you should be able to:
```python
plan = generate_workout_plan("beginner", 30, "full body", "bodyweight only")
print(plan.title) # "30-Minute Beginner Full Body Workout"
print(len(plan.exercises)) # 5-6 exercises
print(plan.exercises[0].name) # "Squats"
```

## Troubleshooting

### Error: "Missing OPENAI_API_KEY"
**Solution:**
- Ensure `.env` file exists in the project root
- Check that `OPENAI_API_KEY=your-key-here` is set
- Restart Jupyter kernel

### Error: "NameError: name 'Field' is not defined"
**Solution:**
```python
from pydantic import BaseModel, Field
```

### Error: "OutputParserException: Failed to parse"
**Causes:**
1. Format instructions not included in prompt
2. LLM didn't follow the format (try temperature=0 for more consistency)
3. Field names in Pydantic model don't match what you told the LLM

**Debug steps:**
```python
response = llm.invoke(prompt)
print(response.content) # See what the LLM actually returned
```

### Error: "Pydantic validation error"
**Solution:**
- Check field types match (int vs str)
- Ensure all required fields are present
- Verify List[Exercise] is used, not just List

### Rate Limit Errors
If you hit OpenAI rate limits:
```python
import time
time.sleep(1) # Add delay between requests
```

Or reduce the number of test cases.

## Extension Ideas

Once you've completed the basic project:

1. **Add nutrition advice:**
 ```python
 class Meal(BaseModel):
 name: str
 calories: int

 # Add meals: List[Meal] to WorkoutPlan
 ```

2. **Weekly plans:**
 ```python
 class WeeklyPlan(BaseModel):
 week_number: int
 days: List[WorkoutPlan]
 ```

3. **Progressive difficulty:**
 Create a function that generates a 4-week plan that gets progressively harder.

4. **Exercise substitutions:**
 Allow users to specify exercises they can't do and generate alternatives.

## Time Breakdown

- Task 1: 5 minutes (Define Exercise)
- Task 2: 5 minutes (Define WorkoutPlan)
- Task 3: 3 minutes (Create Parser)
- Task 4: 7 minutes (Create Template)
- Task 5: 10 minutes (Generate Function)

**Total:** ~30 minutes

## Success Criteria

You've successfully completed this project if:
- All validation tests pass
- You can generate workout plans with different parameters
- The output is structured (not just text)
- You understand the prompt → LLM → parser flow

## Next Steps

Compare your solution with `project_solution.ipynb` to see:
- Alternative approaches
- Code comments explaining the "why"
- Extension examples

Then move on to **Day 2: Chains & LCEL** to learn how to chain multiple LLM calls together!

## Questions?

Common questions and answers:

**Q: Why use Pydantic instead of regular Python dictionaries?**
A: Pydantic provides automatic validation, type checking, and clear documentation of expected structure.

**Q: Do I need format_instructions?**
A: Yes! They tell the LLM exactly how to structure its JSON output so the parser can understand it.

**Q: Can I use a different LLM?**
A: Yes! Just change `ChatOpenAI` to `ChatAnthropic` or another provider. The rest of the code stays the same.

**Q: How much will this cost?**
A: With gpt-4o-mini, generating 10-20 workout plans costs approximately $0.01-0.05.

---

Happy coding!
