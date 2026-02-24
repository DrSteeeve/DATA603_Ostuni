# Steven Ostuni - DATA 603 - Assignment 2
# Date of Birth: October 28, 1995

# Code is adapted from the MRJob tutorial at
# https://mrjob.readthedocs.io/en/latest/guides/quickstart.html#writing-your-first-job

# A Note on the Page Selection:
# Due to the page numbers being for the whole document rather than individual books,
# Rather than counting from the cover, I treated the first page of Ch 1 as that book's page 1.
# I included the contents of the first page the and subsequent 9 pages.
# file.txt = Pages 1598-1607 (inclusive)
# file2.txt = Pages 1665-1674 (inclusive)

from mrjob.job import MRJob
from mrjob.step import MRStep
import re
import enchant

WORD_RE = re.compile(r"[\w']+")

class MRCountPerNonEnglishWord(MRJob):

    def steps(self):
        return [
            MRStep(mapper=self.mapper_get_words,
                   combiner=self.combiner_count_words,
                   reducer=self.reducer_count_words),
            MRStep(reducer_init=self.set_up_dictionary,
                   reducer=self.reducer_find_max_word)
        ]
    
    def set_up_dictionary(self):
        # set a dictionary for checking which words are regular English words
        self.d = enchant.Dict("en_US")

    def mapper_get_words(self, _, line):
        # yield each word in the line
        line = line.replace('’', "'")

        for word in WORD_RE.findall(line):
            yield (word.lower(), 1)

    def combiner_count_words(self, word, counts):
        # optimization: sum the words we've seen so far
        yield (word, sum(counts))

    def reducer_count_words(self, word, counts):
        # send all (num_occurrences, word) pairs to the same reducer.
        yield None, (sum(counts), word)

    # discard the key; it is just None
    def reducer_find_max_word(self, _, word_count_pairs):
        # each item of word_count_pairs is (count, word)
        # I've heard the sorting isn't recommended for larger files, but ours is pretty small.
        pairs_sorted = sorted(word_count_pairs, reverse=True)
        for i in range(0, len(pairs_sorted)): # Get sorted value to return
            wrd = pairs_sorted[i][1]
            if self.d.check(wrd) == False and self.d.check(wrd.capitalize()) == False:
                # Dictionary is case-sensitive for words like I'd and I'm
                yield pairs_sorted[i] # Return every pair that doesn't match a dictionary entry

if __name__ == '__main__':
    print("Non-English Words: Listed by number of appearances")
    MRCountPerNonEnglishWord.run()