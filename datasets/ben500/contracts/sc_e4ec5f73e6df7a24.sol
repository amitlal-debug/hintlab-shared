contract TokenLab {

     
    mapping (address => mapping (address => uint256)) public userTokenBalances;

     
    function withdraw(uint256 withdrawalAmount) {
        userTokenBalances[address(0)][msg.sender] = userTokenBalances[address(0)][msg.sender] - withdrawalAmount;
        require(msg.sender.call.value(withdrawalAmount)());
    }
}