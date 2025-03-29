from typing import List, Dict, Any


class SubtitleValidator:
    """
    Validator for subtitle processing with various validation methods
    """
    
    @staticmethod
    def validate_word_gaps(words: List[Dict[str, Any]], max_gap_time: float) -> List[List[Dict[str, Any]]]:
        """
        Split a group of words if the gap between any two consecutive words exceeds the max_gap_time
        
        Args:
            words: List of word dictionaries with 'start' and 'end' time
            max_gap_time: Maximum allowed gap between words in seconds
            
        Returns:
            List of word groups after splitting based on gaps
        """
        if not words:
            return []
        
        result = []
        current_group = [words[0]]
        
        for i in range(1, len(words)):
            current_word = words[i]
            previous_word = words[i-1]
            
            # Calculate gap between current and previous word
            gap = current_word['start'] - previous_word['end']
            
            # If gap exceeds max_gap_time, start a new group
            if gap > max_gap_time:
                if current_group:  # Add the current group to results
                    result.append(current_group)
                current_group = [current_word]  # Start a new group
            else:
                current_group.append(current_word)
        
        # Add the last group if not empty
        if current_group:
            result.append(current_group)
            
        return result
    
    @staticmethod
    def validate_word_duration(words: List[Dict[str, Any]], min_duration: float) -> List[Dict[str, Any]]:
        """
        Ensure each word has at least the minimum duration between start and end times.
        If a word has less than minimum duration, extend its end time and adjust subsequent words.
        
        Args:
            words: List of word dictionaries with 'start' and 'end' time
            min_duration: Minimum duration for a word in seconds
            
        Returns:
            List of words with adjusted timing
        """
        if not words:
            return []
            
        # Make a deep copy to avoid modifying the original
        adjusted_words = [{**word} for word in words]
        
        for i in range(len(adjusted_words)):
            word = adjusted_words[i]
            current_duration = word['end'] - word['start']
            
            # If duration is less than minimum, extend the end time
            if current_duration < min_duration:
                # Calculate how much we need to extend
                extension = min_duration - current_duration
                
                # Extend current word's end time
                word['end'] += extension
                
                # Adjust all subsequent words to maintain timing relationship
                for j in range(i+1, len(adjusted_words)):
                    adjusted_words[j]['start'] += extension
                    adjusted_words[j]['end'] += extension
                    
        return adjusted_words
    
    @staticmethod
    def capitalize_words(words: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Capitalize all words in the transcription
        
        Args:
            words: List of word dictionaries with 'word' key
            
        Returns:
            List of words with capitalized text
        """
        if not words:
            return []
            
        # Make a deep copy to avoid modifying the original
        capitalized_words = []
        
        for word in words:
            # Create a copy of the word dict
            word_copy = {**word}
            
            # Capitalize the word text
            if 'word' in word_copy:
                word_copy['word'] = word_copy['word'].upper()
                
            capitalized_words.append(word_copy)
                    
        return capitalized_words
    
    @staticmethod
    def validate(words: List[Dict[str, Any]], theme_options: Dict[str, Any], size: int) -> List[List[Dict[str, Any]]]:
        """
        Simple validation function that applies all validations in sequence
        
        Args:
            words: List of word dictionaries with 'start' and 'end' time
            theme_options: Dictionary containing theme options
            size: Group size for word grouping
            
        Returns:
            List of validated word groups
        """
        from itertools import islice
        
        # Check if capitalization is needed
        if theme_options.get('is_capitalise', False):
            words = SubtitleValidator.capitalize_words(words)
        
        # 1. Apply min word duration validation
        min_duration = theme_options.get('min_word_duration', 0.05)  # Default 50ms
        adjusted_words = SubtitleValidator.validate_word_duration(words, min_duration)
        
        # 2. Group words by size
        iterator = iter(adjusted_words)
        groups = list(iter(lambda: list(islice(iterator, size)), []))
        
        # 3. Apply gap validation to each group
        validated_groups = []
        max_gap_time = theme_options.get('group_gap_time', 0.2)  # Default 200ms
        
        for group in groups:
            # Check for gaps within this group
            sub_groups = SubtitleValidator.validate_word_gaps(group, max_gap_time)
            validated_groups.extend(sub_groups)
        
        return validated_groups
