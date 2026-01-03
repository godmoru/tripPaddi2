/** @type {import('next').NextConfig} */
const nextConfig = {
    reactStrictMode: true,
    images: {
        domains: ['cdnjs.cloudflare.com', 'raw.githubusercontent.com'],
    },
};

module.exports = nextConfig;
