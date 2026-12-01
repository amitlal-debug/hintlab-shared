contract KcashVesting {
     
    uint256 public lockStartTimestamp;

     
    mapping(address => uint256) public userStageLimits;

     
    function vestStage() public view returns(uint256) {
        uint256 currentStage = block.timestamp - lockStartTimestamp;

         
        if(currentStage > userStageLimits[msg.sender]) {
            currentStage = userStageLimits[msg.sender];
        }
        return currentStage;
    }
}