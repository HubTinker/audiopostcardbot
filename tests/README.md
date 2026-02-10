# AudioPostcardBot Test Suite

## Overview

This test suite contains **186 comprehensive tests** covering all aspects of the AudioPostcardBot.

## Test Structure

```
tests/
├── __init__.py              # Test package initialization
├── conftest.py              # Pytest configuration and fixtures
├── run_tests.py             # Test runner script
├── test_config.py           # Configuration tests (17 tests)
├── test_states.py           # State management tests (16 tests)
├── test_photo_styles.py     # Photo filter tests (22 tests)
├── test_text_overlay.py     # Text overlay tests (24 tests)
├── test_video_generator.py  # Video generation tests (15 tests)
├── test_utils.py            # Utility function tests (20 tests)
├── test_integration.py      # Integration tests (15 tests)
├── test_boundaries.py       # Boundary value tests (29 tests)
└── test_invalid_inputs.py   # Invalid input tests (26 tests)
```

## Running Tests

### Run all tests
```bash
cd audiopostcardbot
python -m pytest tests/ -v
```

### Run specific test file
```bash
python -m pytest tests/test_config.py -v
```

### Run with coverage report
```bash
python -m pytest tests/ --cov=. --cov-report=html
```

### Run without slow tests
```bash
python -m pytest tests/ -v -m "not slow"
```

### Run integration tests only
```bash
python -m pytest tests/test_integration.py -v
```

### Run boundary tests
```bash
python -m pytest tests/test_boundaries.py -v
```

### Run using test runner
```bash
python tests/run_tests.py
```

## Test Categories

### TC001-TC017: Configuration Tests
- Environment variable handling
- Directory creation
- Video format definitions
- Style definitions
- Limit constants
- Aspect ratio validation

### TC018-TC033: State Management Tests
- User data initialization
- State transitions
- Reset functionality
- File cleanup on reset
- Memory management
- Edge cases (user_id = 0, negative, large)

### TC034-TC055: Photo Style Tests
- All 5 filter styles (original, bw, sepia, vintage, bright)
- Individual filter functions
- Extreme image sizes
- Color accuracy
- Error handling

### TC056-TC080: Text Overlay Tests
- Basic text rendering
- Position options (center, bottom)
- Text wrapping
- Font handling
- Special characters and unicode
- Shadow effects

### TC081-TC095: Video Generator Tests
- Video generation with different formats
- OGG to WAV conversion
- Error handling
- Image resizing logic
- Cleanup behavior

### TC096-TC115: Utility Function Tests
- File cleanup
- Duration formatting
- Safe file removal
- Cleanup scheduler
- Edge cases

### TC116-TC130: Integration Tests
- Complete workflows
- Component interactions
- Data flow
- Error scenarios
- Performance tests

### TC131-TC159: Boundary Tests
- Extreme input values
- Image size boundaries
- Color boundaries
- State boundary values
- Duration boundaries
- File path edge cases

### TC160-TC186: Invalid Input Tests
- Invalid file types
- Malformed inputs
- Injection attacks
- Type confusion
- Resource exhaustion

## Test Labels

Each test has a unique label (TC###) for easy reference:
- **TC**: Test Case
- Numbered sequentially from 001 to 186

## Expected Results

### Valid Inputs
- ✅ All style filters apply correctly
- ✅ Text renders with proper positioning
- ✅ Videos generate in all formats
- ✅ State transitions work properly
- ✅ Files are cleaned up correctly

### Invalid Inputs (Graceful Degradation)
- ✅ Non-existent files return False/None
- ✅ Invalid styles default to original
- ✅ Empty text doesn't crash
- ✅ Special characters are handled
- ✅ Large files are rejected appropriately

### Edge Cases
- ✅ 1x1 pixel images work
- ✅ Unicode paths work
- ✅ Very long text wraps
- ✅ Zero durations format correctly
- ✅ Memory is managed properly

## Security Tests

The test suite includes security validation:
- SQL injection attempts
- Command injection
- Path traversal
- Null byte injection
- HTML/Script injection
- Resource exhaustion

## Performance Tests

- Many concurrent users (500+)
- Large image processing
- Long text handling
- File cleanup under load

## Notes

1. **MoviePy tests** may be slow and require FFmpeg
2. **Video generation tests** create actual video files
3. **Integration tests** test multiple components together
4. **Boundary tests** push limits of the system
5. **Security tests** validate input sanitization

## Coverage

The test suite aims for:
- **Unit tests**: 100% coverage of utility functions
- **Integration tests**: All major workflows
- **Edge cases**: All boundary conditions
- **Error handling**: All error paths

## Adding New Tests

When adding new features, add tests following the pattern:
```python
def test_description(self):
    """TC###: Brief description of what is being tested"""
    # Test code here
    assert condition, "Error message"
```