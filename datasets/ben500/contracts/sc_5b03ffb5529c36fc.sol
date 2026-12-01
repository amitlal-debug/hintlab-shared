contract ShareXTokenVault {

     
    mapping(address => uint256) public tokenAllocations;

     
    mapping(address => uint256) public unlockTimestamps;

     
    mapping(address => uint256) public tokensClaimed;

     
    modifier onlyTokenOwner {
        require(tokenAllocations[msg.sender] > 0, "No tokens allocated");
        _;
    }

     
    function canCollectTokens() public view onlyTokenOwner returns(bool) {
        return block.timestamp > unlockTimestamps[msg.sender] && tokensClaimed[msg.sender] == 0;
    }
}