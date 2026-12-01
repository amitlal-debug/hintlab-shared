contract Distribution {
    uint256 public durationPerStage;   
    uint256 public deploymentTime;     

     
    function getStage() public view returns(uint16) {
        return uint16(uint256(block.timestamp) - (deploymentTime) / (durationPerStage));
    }
}