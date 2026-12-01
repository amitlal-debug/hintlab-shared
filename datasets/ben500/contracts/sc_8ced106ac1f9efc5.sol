contract BaseICOTokenWithBonus {
    uint public bonusReleaseTime;
    mapping(address => uint) public tokenBalances;
    mapping(address => uint) public bonusTokenBalances;

    function getAllowedForTransferTokens(address sender) public view returns (uint) {
        return (bonusReleaseTime >= block.timestamp) ?
            tokenBalances[sender] - bonusTokenBalances[sender] :
            tokenBalances[sender];
    }
}