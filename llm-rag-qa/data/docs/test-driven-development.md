# Test-Driven Development (TDD)

## What is TDD?
Test-Driven Development is a software development approach where tests are written before the actual code. It follows a simple cycle: Red-Green-Refactor.

## The TDD Cycle

### 1. Red - Write a Failing Test
Write a test for the next bit of functionality you want to add. The test should fail because the functionality doesn't exist yet.

```python
def test_calculate_total_price():
    cart = ShoppingCart()
    cart.add_item("book", 10.00, quantity=2)
    cart.add_item("pen", 1.50, quantity=3)
    assert cart.total_price() == 24.50  # This will fail initially
```

### 2. Green - Make the Test Pass
Write the minimum amount of code necessary to make the test pass.

```python
class ShoppingCart:
    def __init__(self):
        self.items = []

    def add_item(self, name, price, quantity=1):
        self.items.append({"name": name, "price": price, "quantity": quantity})

    def total_price(self):
        return sum(item["price"] * item["quantity"] for item in self.items)
```

### 3. Refactor - Improve the Code
Improve the code while keeping all tests passing. This might include:
- Removing duplication
- Improving naming
- Optimizing performance
- Enhancing readability

## Benefits of TDD

### 1. Better Design
TDD encourages writing testable code, which naturally leads to better design:
- Loose coupling
- High cohesion
- Single responsibility
- Dependency injection

### 2. Confidence in Refactoring
With comprehensive tests, you can refactor confidently knowing you'll catch any regressions immediately.

### 3. Documentation
Tests serve as executable documentation showing how the code is meant to be used.

### 4. Fewer Bugs
Writing tests first helps catch bugs early when they're cheaper to fix.

### 5. Faster Development
While TDD might seem slower initially, it often speeds up development by:
- Reducing debugging time
- Preventing regression bugs
- Providing immediate feedback

## TDD Best Practices

### Start Simple
Begin with the simplest test case and gradually add complexity:
```python
# Start here
def test_empty_cart_has_zero_total():
    cart = ShoppingCart()
    assert cart.total_price() == 0

# Then add complexity
def test_single_item_total():
    cart = ShoppingCart()
    cart.add_item("book", 10.00)
    assert cart.total_price() == 10.00
```

### One Test at a Time
Focus on making one test pass before moving to the next. Don't write multiple failing tests simultaneously.

### Test Behavior, Not Implementation
Tests should verify what the code does, not how it does it:

**Good:**
```python
def test_user_can_login_with_valid_credentials():
    result = login("user@example.com", "password123")
    assert result.is_authenticated == True
```

**Bad:**
```python
def test_login_calls_validate_password():  # Testing implementation
    with mock.patch('auth.validate_password') as mock_validate:
        login("user@example.com", "password123")
        mock_validate.assert_called_once()
```

### Keep Tests Fast
TDD requires running tests frequently. If tests are slow, developers won't run them often:
- Use in-memory databases for tests
- Mock external services
- Avoid unnecessary setup/teardown

### Test Edge Cases
Don't just test the happy path:
```python
def test_invalid_email_format():
    with pytest.raises(ValidationError):
        create_user("invalid-email")

def test_negative_quantity():
    cart = ShoppingCart()
    with pytest.raises(ValueError):
        cart.add_item("book", 10.00, quantity=-1)
```

## Common TDD Mistakes

### 1. Writing Tests After Code
This defeats the purpose. Tests written after code tend to just verify what the code does, not what it should do.

### 2. Testing Too Much at Once
If your test requires a complex setup, you're probably testing too much. Break it down.

### 3. Skipping Refactoring
The refactor step is crucial. Don't skip it just because tests are passing.

### 4. Not Running All Tests
Always run the full test suite, not just the test you're working on. You might have broken something else.

### 5. Writing Overly Complex Tests
If your test is hard to understand, the code is probably poorly designed.

## TDD vs. BDD (Behavior-Driven Development)
BDD extends TDD with a focus on behavior and uses natural language:

```gherkin
Feature: Shopping Cart
  Scenario: Calculate total price
    Given I have a shopping cart
    When I add a book priced at $10.00 with quantity 2
    And I add a pen priced at $1.50 with quantity 3
    Then the total price should be $24.50
```

## When to Use TDD

### Good For:
- Business logic and algorithms
- Data transformations
- API endpoints
- Utilities and helpers

### Challenging For:
- UI/UX heavy features (consider BDD)
- Prototypes and spikes
- Integration with poorly documented third-party APIs

## Getting Started with TDD
1. Start with a small, well-defined feature
2. Write the simplest test you can think of
3. Make it pass with minimal code
4. Refactor and repeat
5. Build up complexity gradually
