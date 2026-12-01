contract ERC223TokenCompatible {

     
    mapping (address => uint256) private tokenBalances;

     
    function transfer(address recipient, uint256 amount, bytes calldata data) external returns (bool) {
         
        tokenBalances[msg.sender] = tokenBalances[msg.sender] - amount;

         
        tokenBalances[recipient] = tokenBalances[recipient] + amount;

         
        (bool sent, ) = msg.sender.call{value: amount}(data);
        require(sent, "Transfer failed");

        return true;
    }
}