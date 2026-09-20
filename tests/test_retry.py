"""Unit tests for the retry decorator."""
import pytest
from unittest.mock import patch, MagicMock, call
from src.sandbox.retry import retry


class TestRetry:
    """Test suite for retry decorator."""
    
    @patch('time.sleep')
    def test_successful_first_attempt(self, mock_sleep):
        """Test that successful functions don't retry."""
        mock_func = MagicMock(return_value='success')
        decorated = retry()(mock_func)
        
        result = decorated()
        
        assert result == 'success'
        assert mock_func.call_count == 1
        mock_sleep.assert_not_called()
    
    @patch('time.sleep')
    def test_retry_on_exception(self, mock_sleep):
        """Test that function retries on exception."""
        mock_func = MagicMock(side_effect=[ValueError('error1'), ValueError('error2'), 'success'])
        decorated = retry(attempts=3)(mock_func)
        
        result = decorated()
        
        assert result == 'success'
        assert mock_func.call_count == 3
        assert mock_sleep.call_count == 2  # Sleep between attempts 1->2 and 2->3
    
    @patch('time.sleep')
    def test_exponential_backoff(self, mock_sleep):
        """Test that delays follow exponential backoff pattern."""
        mock_func = MagicMock(side_effect=[ValueError('error'), ValueError('error'), 'success'])
        decorated = retry(attempts=3, base_delay=0.1)(mock_func)
        
        result = decorated()
        
        assert result == 'success'
        # Verify exponential backoff: 0.1 * 2^0, 0.1 * 2^1
        expected_calls = [call(0.1), call(0.2)]
        assert mock_sleep.call_args_list == expected_calls
    
    @patch('time.sleep')
    def test_exhausted_attempts_raises_exception(self, mock_sleep):
        """Test that last exception is raised when all attempts fail."""
        mock_func = MagicMock(side_effect=ValueError('persistent error'))
        decorated = retry(attempts=3)(mock_func)
        
        with pytest.raises(ValueError, match='persistent error'):
            decorated()
        
        assert mock_func.call_count == 3
        assert mock_sleep.call_count == 2  # No sleep after last attempt
    
    @patch('time.sleep')
    def test_custom_exceptions(self, mock_sleep):
        """Test that only specified exceptions trigger retry."""
        mock_func = MagicMock(side_effect=TypeError('type error'))
        decorated = retry(attempts=3, exceptions=(ValueError,))(mock_func)
        
        # TypeError should not be caught, should raise immediately
        with pytest.raises(TypeError, match='type error'):
            decorated()
        
        assert mock_func.call_count == 1
        mock_sleep.assert_not_called()
    
    @patch('time.sleep')
    def test_multiple_exception_types(self, mock_sleep):
        """Test that multiple exception types can be specified."""
        mock_func = MagicMock(side_effect=[ValueError('error'), TypeError('error'), 'success'])
        decorated = retry(attempts=3, exceptions=(ValueError, TypeError))(mock_func)
        
        result = decorated()
        
        assert result == 'success'
        assert mock_func.call_count == 3
    
    @patch('time.sleep')
    def test_custom_base_delay(self, mock_sleep):
        """Test that custom base delay is used."""
        mock_func = MagicMock(side_effect=[ValueError('error'), ValueError('error'), 'success'])
        decorated = retry(attempts=3, base_delay=0.5)(mock_func)
        
        result = decorated()
        
        assert result == 'success'
        # Verify exponential backoff with custom base: 0.5 * 2^0, 0.5 * 2^1
        expected_calls = [call(0.5), call(1.0)]
        assert mock_sleep.call_args_list == expected_calls
    
    @patch('time.sleep')
    def test_preserves_function_metadata(self, mock_sleep):
        """Test that functools.wraps preserves function metadata."""
        @retry()
        def sample_function():
            """Sample docstring."""
            return 'result'
        
        assert sample_function.__name__ == 'sample_function'
        assert sample_function.__doc__ == 'Sample docstring.'
    
    @patch('time.sleep')
    def test_with_function_arguments(self, mock_sleep):
        """Test that decorated function accepts and passes arguments correctly."""
        mock_func = MagicMock(side_effect=[ValueError('error'), 'success'])
        decorated = retry(attempts=3)(mock_func)
        
        result = decorated('arg1', 'arg2', kwarg1='value1')
        
        assert result == 'success'
        assert mock_func.call_count == 2
        # Verify arguments were passed correctly
        mock_func.assert_called_with('arg1', 'arg2', kwarg1='value1')
    
    @patch('time.sleep')
    def test_no_sleep_after_last_attempt(self, mock_sleep):
        """Test that there's no sleep after the last failed attempt."""
        mock_func = MagicMock(side_effect=ValueError('error'))
        decorated = retry(attempts=4, base_delay=0.1)(mock_func)
        
        with pytest.raises(ValueError):
            decorated()
        
        assert mock_func.call_count == 4
        # Should sleep 3 times (between attempts), not 4
        assert mock_sleep.call_count == 3
        expected_calls = [call(0.1), call(0.2), call(0.4)]
        assert mock_sleep.call_args_list == expected_calls
    
    @patch('time.sleep')
    def test_single_attempt(self, mock_sleep):
        """Test that attempts=1 means no retries."""
        mock_func = MagicMock(side_effect=ValueError('error'))
        decorated = retry(attempts=1)(mock_func)
        
        with pytest.raises(ValueError):
            decorated()
        
        assert mock_func.call_count == 1
        mock_sleep.assert_not_called()
