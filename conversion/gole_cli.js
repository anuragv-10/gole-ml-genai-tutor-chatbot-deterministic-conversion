
import {
    toGole,
    golePairs,
    goleCount,
    fromGole
} from "@gole-number-system/gole-core";

const input = process.argv[2];
const operation = process.argv[3] || "toGole";

function main() {
    if (!input) {
        throw new Error("Input is required.");
    }

    if (operation === "toGole") {
        if (!/^\d+$/.test(input)) {
            throw new Error("Input must contain decimal digits only.");
        }

        const result = {
            operation: "toGole",
            original: input,
            prepared: toGole(input),
            pairs: golePairs(input),
            symbolCount: goleCount(input),
            gole: toGole(input)
        };

        console.log(JSON.stringify(result));
        return;
    }

    if (operation === "fromGole") {
        const result = {
            operation: "fromGole",
            original: input,
            decimal: fromGole(input)
        };

        console.log(JSON.stringify(result));
        return;
    }

    throw new Error(
        "Unsupported operation. Use toGole or fromGole."
    );
}

try {
    main();
} catch (error) {
    console.error(error.message);
    process.exit(1);
}
