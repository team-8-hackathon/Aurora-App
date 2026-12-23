from .blog import blogs
from .splashparagraph import splash_paragraphs
from .testimonial import testimonials
from .topic import topics


def starter_content():
    """Everything a new Aurora site needs to look complete, not yet saved."""
    new_topics = topics()
    return new_topics + blogs(new_topics) + testimonials() + splash_paragraphs()
