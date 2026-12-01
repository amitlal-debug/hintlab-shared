contract AdditionalToken {
    uint256 public totalTokens = 1999;

    mapping(uint256 => uint256) public yearlyMaxAmount;

    function mint(uint256 _mintAmount) public returns (bool) {
        uint256 currentTimestamp = block.timestamp;
        uint256 currentYear = currentTimestamp / 31536000;

        if (yearlyMaxAmount[currentYear] == 0) {
            yearlyMaxAmount[currentYear] = totalTokens * _mintAmount / 100;
        }
        return true;
    }
}