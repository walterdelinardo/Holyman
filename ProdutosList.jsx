import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Button } from '@/components/ui/button.jsx'
import { Input } from '@/components/ui/input.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { 
  Package, 
  Search, 
  Plus,
  Edit,
  Trash2,
  AlertTriangle
} from 'lucide-react'

const API_BASE_URL = '/api'

export default function ProdutosList() {
  const [produtos, setProdutos] = useState([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [filteredProdutos, setFilteredProdutos] = useState([])

  useEffect(() => {
    fetchProdutos()
  }, [])

  useEffect(() => {
    if (searchTerm) {
      const filtered = produtos.filter(produto => 
        produto.codigo.toLowerCase().includes(searchTerm.toLowerCase()) ||
        produto.aplicacao.toLowerCase().includes(searchTerm.toLowerCase())
      )
      setFilteredProdutos(filtered)
    } else {
      setFilteredProdutos(produtos)
    }
  }, [searchTerm, produtos])

  const fetchProdutos = async () => {
    try {
      setLoading(true)
      const response = await fetch(`${API_BASE_URL}/produtos`)
      const data = await response.json()
      
      if (data.success) {
        setProdutos(data.data)
        setFilteredProdutos(data.data)
      } else {
        console.error('Erro ao buscar produtos:', data.message)
      }
    } catch (error) {
      console.error('Erro na requisição:', error)
    } finally {
      setLoading(false)
    }
  }

  const formatPrice = (price) => {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL'
    }).format(parseFloat(price))
  }

  const getEstoqueStatus = (atual, minimo) => {
    const estoqueAtual = parseFloat(atual)
    const estoqueMinimo = parseFloat(minimo)
    
    if (estoqueAtual <= estoqueMinimo) {
      return { status: 'baixo', color: 'destructive' }
    } else if (estoqueAtual <= estoqueMinimo * 1.5) {
      return { status: 'atenção', color: 'secondary' }
    }
    return { status: 'ok', color: 'default' }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-orange-500"></div>
        <span className="ml-2 text-gray-600">Carregando produtos...</span>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Produtos</h1>
          <p className="text-gray-600">Gerencie seu catálogo de produtos</p>
        </div>
        <Button className="bg-orange-500 hover:bg-orange-600">
          <Plus className="h-4 w-4 mr-2" />
          Novo Produto
        </Button>
      </div>

      {/* Barra de busca */}
      <Card>
        <CardContent className="p-6">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-4 w-4" />
            <Input
              placeholder="Buscar por código ou aplicação..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-10"
            />
          </div>
        </CardContent>
      </Card>

      {/* Estatísticas */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center space-x-2">
              <Package className="h-5 w-5 text-blue-500" />
              <div>
                <p className="text-sm text-gray-600">Total de Produtos</p>
                <p className="text-xl font-bold">{produtos.length}</p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center space-x-2">
              <AlertTriangle className="h-5 w-5 text-orange-500" />
              <div>
                <p className="text-sm text-gray-600">Estoque Baixo</p>
                <p className="text-xl font-bold">
                  {produtos.filter(p => getEstoqueStatus(p.estoque_atual, p.estoque_minimo).status === 'baixo').length}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center space-x-2">
              <Package className="h-5 w-5 text-green-500" />
              <div>
                <p className="text-sm text-gray-600">Produtos Ativos</p>
                <p className="text-xl font-bold">{produtos.filter(p => p.ativo).length}</p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center space-x-2">
              <Search className="h-5 w-5 text-purple-500" />
              <div>
                <p className="text-sm text-gray-600">Resultados</p>
                <p className="text-xl font-bold">{filteredProdutos.length}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Lista de produtos */}
      <Card>
        <CardHeader>
          <CardTitle>Lista de Produtos</CardTitle>
          <CardDescription>
            {filteredProdutos.length} produto(s) encontrado(s)
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b">
                  <th className="text-left py-3 px-4 font-medium text-gray-600">Código</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-600">Aplicação</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-600">Preço</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-600">Estoque</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-600">Status</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-600">Ações</th>
                </tr>
              </thead>
              <tbody>
                {filteredProdutos.slice(0, 50).map((produto) => {
                  const estoqueStatus = getEstoqueStatus(produto.estoque_atual, produto.estoque_minimo)
                  
                  return (
                    <tr key={produto.id} className="border-b hover:bg-gray-50">
                      <td className="py-3 px-4 font-mono text-sm">{produto.codigo}</td>
                      <td className="py-3 px-4">
                        <div className="max-w-md">
                          <p className="text-sm font-medium text-gray-900 truncate">
                            {produto.aplicacao}
                          </p>
                          <p className="text-xs text-gray-500">{produto.unidade_medida}</p>
                        </div>
                      </td>
                      <td className="py-3 px-4 font-medium text-green-600">
                        {formatPrice(produto.preco)}
                      </td>
                      <td className="py-3 px-4">
                        <div className="text-sm">
                          <p className="font-medium">{produto.estoque_atual}</p>
                          <p className="text-gray-500">Mín: {produto.estoque_minimo}</p>
                        </div>
                      </td>
                      <td className="py-3 px-4">
                        <Badge variant={estoqueStatus.color}>
                          {estoqueStatus.status === 'baixo' ? 'Estoque Baixo' : 
                           estoqueStatus.status === 'atenção' ? 'Atenção' : 'OK'}
                        </Badge>
                      </td>
                      <td className="py-3 px-4">
                        <div className="flex space-x-2">
                          <Button variant="ghost" size="sm">
                            <Edit className="h-4 w-4" />
                          </Button>
                          <Button variant="ghost" size="sm" className="text-red-600 hover:text-red-700">
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </div>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
            
            {filteredProdutos.length > 50 && (
              <div className="mt-4 text-center">
                <p className="text-sm text-gray-600">
                  Mostrando 50 de {filteredProdutos.length} produtos. Use a busca para filtrar.
                </p>
              </div>
            )}
            
            {filteredProdutos.length === 0 && (
              <div className="text-center py-8">
                <Package className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">Nenhum produto encontrado</h3>
                <p className="text-gray-600">
                  Tente ajustar os termos de busca ou adicione novos produtos.
                </p>
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

