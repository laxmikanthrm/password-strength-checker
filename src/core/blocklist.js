// Common and breached passwords, bundled with the app so nothing is sent over the network.
// Sources: the most frequent entries in public breach-frequency lists (e.g. SecLists top lists).
// Stored lower-case; the analyzer normalises input before checking.
const COMMON = `
123456 password 123456789 12345678 12345 qwerty 1234567 111111 1234567890 123123
abc123 1234 password1 iloveyou 1q2w3e4r 000000 qwerty123 zaq12wsx dragon sunshine
princess letmein 654321 monkey 27653 1qaz2wsx 123321 qwertyuiop superman asdfghjkl
football baseball welcome admin login master hello freedom whatever qazwsx trustno1
shadow michael jordan harley ranger hunter buster soccer hockey killer george
charlie andrew michelle love jessica pepper daniel access 696969 batman thomas
tigger robert matthew starwars computer ginger summer cheese corvette taylor merlin
mustang secret secret123 passw0rd p@ssword p@ssw0rd changeme default guest root
test test123 user abcdef abcd1234 a1b2c3 aa123456 asdf asdfgh 1qazxsw2 zxcvbnm
zxcvbn qwe123 q1w2e3r4 q1w2e3r4t5 987654321 777777 888888 999999 121212 112233
123qwe 123abc 159753 147258369 password123 password12 password! admin123 admin1
administrator iloveyou1 lovely flower angel samsung apple google facebook linkedin
yahoo microsoft windows letmein1 welcome1 welcome123 football1 monkey1 dragon1
baseball1 sunshine1 princess1 charlie1 hello123 hello1 qwerty1 qwertyu chocolate
cookie banana orange purple blink182 pokemon naruto superman1 batman1 spiderman
liverpool chelsea arsenal barcelona realmadrid manchester united newyork london
america canada india pakistan mexico brazil jesus christ blessed family forever
friends iloveu loveme lovers happy smile beautiful sweet sweetheart angel1 tinkle
whatever1 nothing nopassword qwerty12 asdf1234 zaq1zaq1 1q2w3e 1q2w3e4r5t 11111111
00000000 12341234 123654 654321a 5201314 woaini 666666 caonima 1314520 dearbook
monday friday spring winter autumn january august september october november
december student school teacher college university summer2024 summer2025 winter2025
spring2026 fall2026 password2024 password2025 password2026 welcome2025 welcome2026
`;

export const BLOCKLIST = new Set(COMMON.split(/\s+/).filter(Boolean));

// Dictionary words people often build passwords around. A match here is a weaker
// signal than the blocklist, so it lowers the score instead of zeroing it.
const WORDS = `
password pass word admin user login welcome hello love dragon monkey master
shadow sunshine princess football baseball soccer hockey summer winter spring
autumn secret letmein qwerty iloveyou freedom computer internet school student
teacher family friend money happy angel flower orange purple banana cookie
cheese pepper ginger tiger lion eagle falcon wolf bear horse kitty puppy
`;

export const COMMON_WORDS = WORDS.split(/\s+/).filter((w) => w.length >= 4);
