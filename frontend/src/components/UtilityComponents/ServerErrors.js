import React from 'react';

const FALLBACK = 'Something went wrong. Please try again.';

// The API sends errors as text, a list, or lists grouped by field.
const messages = (errors) => {
    if (!errors) return [];
    if (typeof errors === 'string') return [errors];
    return Object.values(errors).flatMap(messages);
};

// Shows why the server rejected a save. `response` is what the thunk returned.
const ServerErrors = ({ response }) => {
    if (!response) return null;
    const found = messages(response.errors);
    return (found.length ? found : [FALLBACK]).map(message => (
        <p className='errors' role='alert' key={message}>{message}</p>
    ));
};

export default ServerErrors;
