// Keep these in step with the server: app/aws_helpers.py and app/config.py
export const IMAGE_TYPES = '.png,.jpg,.jpeg,.gif';
const MAX_BYTES = 10 * 1024 * 1024;

// Why the server would refuse this file, or null if it looks fine.
export const imageProblem = (file) => {
    if (!/\.(png|jpe?g|gif)$/i.test(file.name)) return 'Please choose a PNG, JPG or GIF image.';
    if (file.size >= MAX_BYTES) return 'Images must be smaller than 10 MB.';
    return null;
};
