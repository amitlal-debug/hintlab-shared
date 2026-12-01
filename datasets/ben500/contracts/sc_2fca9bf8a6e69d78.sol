contract KcashVesting {
    uint256 public startLockTimestamp;   

    mapping(address => uint256) public userStageSettings;   
    mapping(address => uint256) public userLockDurations;   

     
    function vestStage() public view returns(uint256){
        uint256 monthsPerStage = 100;   
        uint256 currentStage = (block.timestamp - (startLockTimestamp)) / (monthsPerStage);

         
        if(currentStage > userStageSettings[msg.sender]){
            currentStage = userStageSettings[msg.sender];
        }

        return currentStage;
    }
}